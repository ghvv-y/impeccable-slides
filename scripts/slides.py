#!/usr/bin/env python3
"""impeccable-slides: a deterministic design checker for PowerPoint decks.

Reads .pptx files with python-pptx and reports measurable problems:
text that is likely clipped or off the slide, type that is too small for a
projected deck, crowded slides, weak contrast, typography drift, missing alt
text, blurry pictures, and leftover placeholder copy.

This tool reports *evidence*, not taste. A finding is a prompt to look at the
slide; rendering is the final authority on whether text really overflows.

Usage:
    python slides.py check deck.pptx
    python slides.py check deck.pptx --json
    python slides.py check deck.pptx --only off-canvas,tiny-text
    python slides.py outline deck.pptx
    python slides.py rules

Exit codes: 0 = clean, 2 = findings at or above the selected severity, 1 = error.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable
import xml.etree.ElementTree as ET

VERSION = "0.1.0"
EMU_PER_INCH = 914400.0
DEFAULT_FONT_PT = 18.0

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS = {"a": A_NS}

RULES: dict[str, tuple[str, str]] = {
    "off-canvas": ("P0", "A shape extends past the slide edge, so its content is clipped in exports and presentation mode."),
    "text-overflow-risk": ("P1", "Estimated text height or width exceeds its box. Heuristic estimate; confirm with a render."),
    "tiny-text": ("P1", "Text is too small for a projected slide or sits below its size floor."),
    "wall-of-text": ("P2", "A slide asks the audience to read too much at once."),
    "low-contrast": ("P1", "Text contrast against the measured background is below WCAG AA."),
    "font-sprawl": ("P2", "The deck uses more than three font families, which reads as inconsistent."),
    "image-alt-missing": ("P2", "Pictures have no alt text, which excludes screen-reader users."),
    "image-low-resolution": ("P2", "A picture is displayed larger than its pixel dimensions support."),
    "placeholder-text": ("P1", "Unfinished template or lorem-ipsum copy is still on a slide."),
    "empty-slide": ("P1", "A slide has no visible text, pictures, charts, or tables."),
}

SEVERITY_ORDER = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}

# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------


def _in(emu: Any) -> float:
    """EMU (or a python-pptx Length) to inches."""
    if emu is None:
        return 0.0
    return float(emu) / EMU_PER_INCH


def _r(x: float, n: int = 2) -> float:
    return round(float(x), n)


def _strip_ws(text: str) -> str:
    return re.sub(r"\s+", "", text or "")


def _one_line(text: str, limit: int = 80) -> str:
    t = re.sub(r"\s+", " ", text or "").strip()
    return t if len(t) <= limit else t[: limit - 1] + "…"


def _is_cjk(ch: str) -> bool:
    return unicodedata.east_asian_width(ch) in ("W", "F") and ord(ch) > 0x2E7F


def _visual_chars(text: str) -> int:
    """Count visible characters, ignoring whitespace."""
    return len(_strip_ws(text))


def _char_em(ch: str) -> float:
    """Rough advance width of a character, in em."""
    if ch == "\t":
        return 0.8
    if ord(ch) < 128:
        if ch == " ":
            return 0.28
        if ch.isdigit():
            return 0.56
        if ch.isupper():
            return 0.66
        if ch in "ilI.,;:'|!":
            return 0.29
        if ch in "mwMW@":
            return 0.86
        return 0.51
    if _is_cjk(ch):
        return 1.0
    if unicodedata.combining(ch):
        return 0.0
    return 0.56


# --------------------------------------------------------------------------
# colour helpers
# --------------------------------------------------------------------------


def _hex_to_rgb(value: str) -> tuple[float, float, float]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def _rgb_to_hex(r: float, g: float, b: float) -> str:
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v * 255))) for v in (r, g, b))


def _adjust_brightness(value: str, brightness: float) -> str:
    """Approximate PowerPoint's brightness (tint/shade) modifier in HLS."""
    if not brightness:
        return value.upper()
    r, g, b = _hex_to_rgb(value)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if brightness > 0:
        l = l * (1.0 - brightness) + brightness
    else:
        l = l * (1.0 + brightness)
    l = max(0.0, min(1.0, l))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return _rgb_to_hex(r, g, b)


def _relative_luminance(hex_color: str) -> float:
    def channel(v: int) -> float:
        c = v / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (int(hex_color.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg: str, bg: str) -> float:
    """WCAG 2.x contrast ratio between two #RRGGBB colours."""
    l1 = _relative_luminance(fg)
    l2 = _relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def _load_theme_palette(pptx_path: str) -> dict[str, str]:
    """Parse the first theme part into {'dk1': 'RRGGBB', ...}."""
    palette: dict[str, str] = {}
    try:
        with zipfile.ZipFile(pptx_path) as zf:
            names = sorted(
                (n for n in zf.namelist() if re.fullmatch(r"ppt/theme/theme\d+\.xml", n)),
                key=lambda n: (n != "ppt/theme/theme1.xml", n),
            )
            if not names:
                return palette
            root = ET.fromstring(zf.read(names[0]))
    except Exception:
        return palette
    scheme = root.find(".//a:clrScheme", NS)
    if scheme is None:
        return palette
    for child in scheme:
        tag = child.tag.split("}")[-1]
        for candidate in ("srgbClr", "sysClr"):
            node = child.find("a:" + candidate, NS)
            if node is not None:
                val = node.get("val") if candidate == "srgbClr" else node.get("lastClr")
                if val and re.fullmatch(r"[0-9A-Fa-f]{6}", val):
                    palette[tag] = "#" + val.upper()
                break
    return palette


_THEME_SLOT = {
    "TEXT_1": "dk1",
    "DARK_1": "dk1",
    "TEXT_2": "dk2",
    "DARK_2": "dk2",
    "BACKGROUND_1": "lt1",
    "LIGHT_1": "lt1",
    "BACKGROUND_2": "lt2",
    "LIGHT_2": "lt2",
    "HYPERLINK": "hlink",
    "FOLLOWED_HYPERLINK": "folHlink",
    "ACCENT_1": "accent1",
    "ACCENT_2": "accent2",
    "ACCENT_3": "accent3",
    "ACCENT_4": "accent4",
    "ACCENT_5": "accent5",
    "ACCENT_6": "accent6",
}


def _color_format_hex(cf: Any, palette: dict[str, str]) -> str | None:
    """Resolve a python-pptx ColorFormat to #RRGGBB, or None if unresolvable."""
    from pptx.enum.dml import MSO_COLOR_TYPE

    try:
        ctype = cf.type
    except Exception:
        return None
    if ctype is None:
        return None
    if ctype == MSO_COLOR_TYPE.RGB:
        try:
            value = "#" + str(cf.rgb).upper()
        except Exception:
            return None
    elif ctype == MSO_COLOR_TYPE.SCHEME:
        try:
            tc = cf.theme_color
            name = getattr(tc, "name", None) or str(tc).split()[0]
            slot = _THEME_SLOT.get(name)
            if slot is None and name.startswith("ACCENT_"):
                slot = "accent" + name.split("_")[-1]
            base = palette.get(slot or "")
            if not base:
                return None
            value = base
        except Exception:
            return None
    else:
        return None
    try:
        brightness = float(cf.brightness or 0.0)
    except Exception:
        brightness = 0.0
    return _adjust_brightness(value, brightness)


def _shape_fill(shape: Any, palette: dict[str, str]) -> tuple[str | None, str]:
    """Return (hex, state) for a shape's fill. state in solid|none|unknown."""
    from pptx.enum.dml import MSO_FILL

    try:
        fill = shape.fill
        ftype = fill.type
    except Exception:
        return None, "none"
    if ftype is None or ftype == MSO_FILL.BACKGROUND:
        return None, "none"
    if ftype == MSO_FILL.SOLID:
        try:
            hex_value = _color_format_hex(fill.fore_color, palette)
        except Exception:
            hex_value = None
        if hex_value is None:
            return None, "unknown"
        return hex_value, "solid"
    return None, "unknown"


def _slide_background(slide: Any, palette: dict[str, str]) -> str | None:
    """Resolve a solid slide/layout/master background to hex. None if unknown."""
    for owner in (slide, slide.slide_layout, slide.slide_layout.slide_master):
        try:
            fill = owner.background.fill
            ftype = fill.type
        except Exception:
            continue
        if ftype is None:
            continue
        from pptx.enum.dml import MSO_FILL

        if ftype == MSO_FILL.SOLID:
            hex_value = _color_format_hex(fill.fore_color, palette)
            if hex_value:
                return hex_value
            return None
        if ftype != MSO_FILL.BACKGROUND:
            return None
    return "#FFFFFF"


# --------------------------------------------------------------------------
# shape inventory
# --------------------------------------------------------------------------


@dataclass
class Item:
    shape: Any
    kind: str  # text | table | picture | chart | shape
    name: str
    left: float
    top: float
    width: float
    height: float
    z: int
    depth: int = 0

    @property
    def right(self) -> float:
        return self.left + self.width

    @property
    def bottom(self) -> float:
        return self.top + self.height

    @property
    def area(self) -> float:
        return max(0.0, self.width) * max(0.0, self.height)


def _group_child_transform(group: Any, abs_left: float, abs_top: float, abs_w: float, abs_h: float):
    """Return (origin_x, origin_y, scale_x, scale_y) mapping child EMU -> inches."""
    try:
        el = group._element
        xfrm = el.find("./p:grpSpPr/a:xfrm", {"p": "http://schemas.openxmlformats.org/presentationml/2006/main", "a": A_NS})
        if xfrm is None:
            return None
        ch_off = xfrm.find("a:chOff", NS)
        ch_ext = xfrm.find("a:chExt", NS)
        if ch_off is None or ch_ext is None:
            return None
        cx = int(ch_off.get("x", "0"))
        cy = int(ch_off.get("y", "0"))
        cw = int(ch_ext.get("cx", "0"))
        ch = int(ch_ext.get("cy", "0"))
        if cw <= 0 or ch <= 0:
            return None
        sx = (abs_w * EMU_PER_INCH) / cw
        sy = (abs_h * EMU_PER_INCH) / ch
        ox = abs_left - _in(cx) * sx
        oy = abs_top - _in(cy) * sy
        return ox, oy, sx, sy
    except Exception:
        return None


def _classify(shape: Any) -> str | None:
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    shape_type = getattr(shape, "shape_type", None)
    if shape_type == MSO_SHAPE_TYPE.GROUP:
        return "group"
    try:
        if getattr(shape, "has_table", False) and shape.has_table:
            return "table"
    except Exception:
        pass
    try:
        if getattr(shape, "has_chart", False) and shape.has_chart:
            return "chart"
    except Exception:
        pass
    if shape_type in (MSO_SHAPE_TYPE.PICTURE, MSO_SHAPE_TYPE.LINKED_PICTURE):
        return "picture"
    try:
        if shape.has_text_frame and shape.text_frame.text.strip():
            return "text"
    except Exception:
        pass
    return "shape"


def flatten_items(slide: Any) -> list[Item]:
    """Flatten a slide's shapes (including groups) in z-order, in inches."""
    out: list[Item] = []

    def walk(shapes: Any, ox: float, oy: float, sx: float, sy: float, depth: int) -> None:
        for sh in shapes:
            try:
                left = ox + _in(sh.left) * sx
                top = oy + _in(sh.top) * sy
                width = _in(sh.width) * sx
                height = _in(sh.height) * sy
            except Exception:
                continue
            kind = _classify(sh)
            if kind == "group" and depth < 8:
                child_tx = _group_child_transform(sh, left, top, width, height)
                if child_tx is not None:
                    walk(sh.shapes, *child_tx, depth + 1)
                    continue
                continue
            out.append(
                Item(
                    shape=sh,
                    kind=kind or "shape",
                    name=getattr(sh, "name", "") or "",
                    left=left,
                    top=top,
                    width=width,
                    height=height,
                    z=len(out),
                    depth=depth,
                )
            )

    walk(slide.shapes, 0.0, 0.0, 1.0, 1.0, 0)
    return out


def iter_text_frames(item: Item) -> Iterable[Any]:
    if item.kind == "text":
        try:
            yield item.shape.text_frame
        except Exception:
            return
    elif item.kind == "table":
        try:
            for row in item.shape.table.rows:
                for cell in row.cells:
                    yield cell.text_frame
        except Exception:
            return


_FINE_NAME = re.compile(
    r"(?i)footer|caption|source|credit|note|footnote|page|pagenum|slide.?num|date|页脚|页码|来源|来源|注释|脚注"
)
_NUMBER_ONLY = re.compile(r"^[\s\d/／|·.\-–—]*$")
_SOURCE_TEXT = re.compile(r"(?i)^[\s·•.\-]*(数据来源|数据源|资料来源|来源|source|sources)\s*[:：]")


def is_chrome(item: Item, slide_height: float) -> bool:
    """Best-effort classification of footer/caption/page-number shapes."""
    if item.kind == "table":
        return False
    name = item.name.lower()
    if _FINE_NAME.search(name):
        return True
    try:
        if item.kind == "text" and _SOURCE_TEXT.search(item.shape.text_frame.text or ""):
            return True
    except Exception:
        pass
    if slide_height and item.top >= 0.80 * slide_height and item.height <= 0.62:
        return True
    return False


# --------------------------------------------------------------------------
# measurement helpers
# --------------------------------------------------------------------------


@dataclass
class RunInfo:
    text: str
    size: float
    color: str | None
    font: str | None
    east_asian_font: str | None
    bold: bool


def _run_size(run: Any, paragraph: Any, default: float = DEFAULT_FONT_PT) -> float:
    try:
        if run.font.size is not None:
            return float(run.font.size.pt)
    except Exception:
        pass
    try:
        if paragraph.font.size is not None:
            return float(paragraph.font.size.pt)
    except Exception:
        pass
    return default


def _run_fonts(run: Any) -> tuple[str | None, str | None]:
    latin = None
    try:
        latin = run.font.name
    except Exception:
        pass
    east = None
    try:
        rpr = run._r.rPr
        if rpr is not None:
            ea = rpr.find("a:ea", NS)
            if ea is not None:
                east = ea.get("typeface")
    except Exception:
        pass
    return latin, east


def collect_runs(tf: Any, palette: dict[str, str]) -> list[RunInfo]:
    runs: list[RunInfo] = []
    for paragraph in getattr(tf, "paragraphs", []):
        for run in getattr(paragraph, "runs", []):
            text = run.text or ""
            if not text:
                continue
            size = _run_size(run, paragraph)
            color = None
            try:
                color = _color_format_hex(run.font.color, palette)
            except Exception:
                color = None
            latin, east = _run_fonts(run)
            try:
                bold = bool(run.font.bold)
            except Exception:
                bold = False
            runs.append(RunInfo(text=text, size=size, color=color, font=latin, east_asian_font=east, bold=bold))
    return runs


def _paragraph_runs(paragraph: Any, palette: dict[str, str]) -> list[RunInfo]:
    result = []
    for run in getattr(paragraph, "runs", []):
        text = run.text or ""
        if not text:
            continue
        size = _run_size(run, paragraph)
        color = None
        try:
            color = _color_format_hex(run.font.color, palette)
        except Exception:
            pass
        latin, east = _run_fonts(run)
        try:
            bold = bool(run.font.bold)
        except Exception:
            bold = False
        result.append(RunInfo(text=text, size=size, color=color, font=latin, east_asian_font=east, bold=bold))
    return result


def _length_in(value: Any, default_in: float = 0.0) -> float:
    if value is None:
        return default_in
    try:
        return float(value) / EMU_PER_INCH
    except Exception:
        return default_in


def _estimate_tf(tf: Any, box_width: float, box_height: float) -> dict[str, Any]:
    """Estimate whether a text frame's content fits its box.

    Returns {'status': 'ok'|'risk'|'skip', ...}. Deliberately conservative:
    it reports a risk only when the estimate exceeds the available space by a
    visible margin. A rendered slide is the final authority.
    """
    from pptx.enum.text import MSO_AUTO_SIZE
    from pptx.util import Length

    try:
        auto = tf.auto_size
    except Exception:
        auto = None
    if auto is not None and auto != MSO_AUTO_SIZE.NONE:
        return {"status": "skip", "reason": "auto-fit text frame"}

    margin_l = _length_in(getattr(tf, "margin_left", None), 0.1)
    margin_r = _length_in(getattr(tf, "margin_right", None), 0.1)
    margin_t = _length_in(getattr(tf, "margin_top", None), 0.05)
    margin_b = _length_in(getattr(tf, "margin_bottom", None), 0.05)
    avail_w = max(0.05, box_width - margin_l - margin_r)
    avail_h = max(0.02, box_height - margin_t - margin_b)
    wrap = getattr(tf, "word_wrap", None)
    wraps = wrap is not False

    total_h = 0.0
    widest_unwrapped = 0.0
    total_lines = 0
    longest_paragraph = ""

    for paragraph in tf.paragraphs:
        runs = _paragraph_runs(paragraph, {})
        text = "".join(r.text for r in runs)
        if len(text) > len(longest_paragraph):
            longest_paragraph = text
        # If a paragraph has no formatted runs but has text (fields, breaks), use defaults.
        if not runs and paragraph.text:
            runs = [RunInfo(paragraph.text, DEFAULT_FONT_PT, None, None, None, False)]
        level = 0
        try:
            level = int(paragraph.level or 0)
        except Exception:
            level = 0
        usable_w = max(0.05, avail_w - 0.22 * level)

        # tokens: (char or None for newline, width_in, size_pt)
        tokens: list[tuple[str | None, float, float]] = []
        max_size = 0.0
        for r in runs:
            size = r.size or DEFAULT_FONT_PT
            max_size = max(max_size, size)
            for ch in r.text:
                if ch in "\n\v\r":
                    tokens.append((None, 0.0, size))
                else:
                    w = size / 72.0 * _char_em(ch) * (1.04 if r.bold else 1.0)
                    tokens.append((ch, w, size))
        paragraph_widest = 0.0
        lines: list[tuple[float, float]] = []  # (width, max_size)
        cur_w = 0.0
        cur_size = 0.0
        for ch, w, size in tokens:
            if ch is None:
                lines.append((cur_w, cur_size or size))
                cur_w = 0.0
                cur_size = 0.0
                continue
            if wraps and cur_w > 0 and cur_w + w > usable_w:
                lines.append((cur_w, cur_size or size))
                cur_w = 0.0
                cur_size = 0.0
            cur_w += w
            cur_size = max(cur_size, size)
        if cur_w > 0 or cur_size > 0 or not lines:
            lines.append((cur_w, cur_size or max_size or DEFAULT_FONT_PT))
        paragraph_widest = max((lw for lw, _ in lines), default=0.0)

        # Line-height multiple/exact spacing.
        spacing_mult = 1.0
        spacing_pt: float | None = None
        try:
            ls = paragraph.line_spacing
            if isinstance(ls, Length):
                spacing_pt = float(ls.pt)
            elif isinstance(ls, (int, float)):
                spacing_mult = float(ls)
        except Exception:
            pass

        for lw, lsize in lines:
            base_pt = (spacing_pt if spacing_pt is not None else lsize * 1.2 * spacing_mult)
            total_h += base_pt / 72.0
        total_lines += len(lines)
        widest_unwrapped = max(widest_unwrapped, paragraph_widest)

        # Paragraph spacing before/after.
        for attr in ("space_before", "space_after"):
            try:
                val = getattr(paragraph, attr)
                if val is not None:
                    total_h += float(val.pt if hasattr(val, "pt") else val) / 72.0
            except Exception:
                pass

    if not _strip_ws(tf.text):
        return {"status": "skip", "reason": "no text"}

    height_ratio = total_h / avail_h if avail_h > 0 else 0.0
    width_ratio = widest_unwrapped / avail_w if avail_w > 0 else 0.0
    if not wraps and width_ratio > 1.08:
        return {
            "status": "risk",
            "axis": "width",
            "ratio": round(width_ratio, 2),
            "needed_in": round(widest_unwrapped, 2),
            "available_in": round(avail_w, 2),
            "lines": total_lines,
        }
    if height_ratio > 1.12 and (total_h - avail_h) > 0.03:
        return {
            "status": "risk",
            "axis": "height",
            "ratio": round(height_ratio, 2),
            "needed_in": round(total_h, 2),
            "available_in": round(avail_h, 2),
            "lines": total_lines,
        }
    return {"status": "ok", "ratio": round(max(height_ratio, width_ratio), 2)}


def _background_for(item: Item, previous: list[Item], slide: Any, palette: dict[str, str]) -> str | None:
    """Best-effort hex colour directly behind a text shape's centre."""
    # Own fill wins over anything behind it.
    own_hex, own_state = _shape_fill(item.shape, palette)
    if own_state == "solid":
        return own_hex
    if own_state == "unknown":
        return None

    cx = item.left + item.width / 2.0
    cy = item.top + item.height / 2.0
    for other in reversed(previous):
        if not (other.left <= cx <= other.right and other.top <= cy <= other.bottom):
            continue
        if other.kind in ("shape", "text"):
            if other.width <= 0.01 or other.height <= 0.01:
                continue
            hex_value, state = _shape_fill(other.shape, palette)
            if state == "solid":
                return hex_value
            if state == "unknown":
                return None
            continue
        if other.kind in ("picture", "chart", "table"):
            return None
    return _slide_background(slide, palette)


def _picture_alt(item: Item) -> str:
    try:
        from pptx.oxml.ns import qn

        for node in item.shape._element.iter(qn("p:cNvPr")):
            descr = (node.get("descr") or "").strip()
            if descr:
                return descr
    except Exception:
        pass
    return ""


_ALT_FILENAME = re.compile(r"(?i)^[\w\s.\-()\[\]（）]+\.(png|jpe?g|gif|bmp|webp|svg|emf|wmf|tiff?)$")
_ALT_GENERIC = re.compile(r"(?i)^(picture|image|img|图片|图像|图)\s*\d+$")


def _has_meaningful_alt(item: Item) -> bool:
    """True only when the alt text describes the image, not its filename."""
    alt = _picture_alt(item).strip()
    if not alt:
        return False
    if _ALT_FILENAME.match(alt) or _ALT_GENERIC.match(alt):
        return False
    return True


_PLACEHOLDER_RE = re.compile(
    r"(?i)lorem\s+ipsum|dolor\s+sit\s+amet|click\s+to\s+(add|edit)\s+(text|title)|单击此处(添加|编辑)|点击此处(添加|编辑)|\b(TODO|TBD)\b|此处填写|请输入(标题|文本)|标题占位符"
)


# --------------------------------------------------------------------------
# the checks
# --------------------------------------------------------------------------


def _finding(
    findings: list[dict[str, Any]],
    rule: str,
    severity: str,
    slide: int | None,
    message: str,
    *,
    shape: str | None = None,
    evidence: dict[str, Any] | None = None,
    suggestion: str | None = None,
) -> None:
    findings.append(
        {
            "rule": rule,
            "severity": severity,
            "slide": slide,
            "shape": shape,
            "message": message,
            "evidence": evidence or {},
            "suggestion": suggestion,
        }
    )


def _slide_title(slide: Any, items: list[Item], palette: dict[str, str]) -> str:
    try:
        title_shape = slide.shapes.title
        if title_shape is not None and title_shape.text_frame.text.strip():
            return _one_line(title_shape.text_frame.text, 72)
    except Exception:
        pass
    best = None
    best_size = -1.0
    slide_h = max((it.bottom for it in items), default=1.0)
    for it in items:
        if it.kind != "text":
            continue
        if slide_h and it.top > 0.5 * slide_h:
            continue
        for tf in iter_text_frames(it):
            for r in collect_runs(tf, palette):
                if r.size > best_size and _strip_ws(r.text):
                    best_size = r.size
                    best = tf.text if hasattr(tf, "text") else None
    return _one_line(best or "", 72)


def check_deck(
    pptx_path: str,
    *,
    only: set[str] | None = None,
    exclude: set[str] | None = None,
) -> dict[str, Any]:
    from pptx import Presentation

    prs = Presentation(pptx_path)
    slide_w = _in(prs.slide_width)
    slide_h = _in(prs.slide_height)
    palette = _load_theme_palette(pptx_path)
    findings: list[dict[str, Any]] = []

    def enabled(rule: str) -> bool:
        if only and rule not in only:
            return False
        if exclude and rule in exclude:
            return False
        return True

    deck_fonts: set[str] = set()
    text_colors: Counter[str] = Counter()
    total_content_chars = 0
    slide_metrics: list[dict[str, Any]] = []
    total_pictures = 0

    for slide_no, slide in enumerate(prs.slides, 1):
        items = flatten_items(slide)
        title = _slide_title(slide, items, palette)
        text_items = [it for it in items if it.kind in ("text", "table")]
        chrome_items = {id(it) for it in text_items if is_chrome(it, slide_h)}
        tiny_hits: list[dict[str, Any]] = []

        # ---- off-canvas (all shapes with a real extent)
        if enabled("off-canvas"):
            for it in items:
                if it.width <= 0.01 or it.height <= 0.01:
                    continue
                over_l = max(0.0, -it.left)
                over_t = max(0.0, -it.top)
                over_r = max(0.0, it.right - slide_w)
                over_b = max(0.0, it.bottom - slide_h)
                over = max(over_l, over_t, over_r, over_b)
                if over > 0.03:
                    sides = []
                    if over_r > 0.03:
                        sides.append(f"right by {over_r:.2f} in")
                    if over_b > 0.03:
                        sides.append(f"bottom by {over_b:.2f} in")
                    if over_l > 0.03:
                        sides.append(f"left by {over_l:.2f} in")
                    if over_t > 0.03:
                        sides.append(f"top by {over_t:.2f} in")
                    content = it.kind in ("text", "picture", "table", "chart")
                    severity = "P0" if content else "P1"
                    _finding(
                        findings,
                        "off-canvas",
                        severity,
                        slide_no,
                        f"'{it.name}' extends past the slide edge ({'; '.join(sides)}); content is clipped in exports.",
                        shape=it.name,
                        evidence={
                            "left_in": round(it.left, 2),
                            "top_in": round(it.top, 2),
                            "right_in": round(it.right, 2),
                            "bottom_in": round(it.bottom, 2),
                            "slide_width_in": round(slide_w, 2),
                            "slide_height_in": round(slide_h, 2),
                            "kind": it.kind,
                        },
                        suggestion="Move, resize, or reflow the item so its visible content sits inside the slide canvas.",
                    )

        # ---- per text frame: sizes, fonts, colours, overflow
        slide_fonts: set[str] = set()
        content_chars = 0
        content_paragraphs = 0
        longest_paragraph = 0

        for it in text_items:
            chrome = id(it) in chrome_items
            all_runs: list[RunInfo] = []
            frame_texts: list[str] = []
            for tf in iter_text_frames(it):
                runs = collect_runs(tf, palette)
                all_runs.extend(runs)
                frame_texts.append(tf.text or "")
                if not chrome and it.kind == "text":
                    for p in tf.paragraphs:
                        ptext = _strip_ws(p.text or "")
                        if ptext:
                            content_paragraphs += 1
                            longest_paragraph = max(longest_paragraph, len(ptext))
                if not chrome and it.kind == "text" and enabled("text-overflow-risk"):
                    result = _estimate_tf(tf, it.width, it.height)
                    if result.get("status") == "risk":
                        if result.get("axis") == "width":
                            msg = (
                                f"'{it.name}' has word wrap off and needs about {result['needed_in']} in "
                                f"of width, but only {result['available_in']} in is usable."
                            )
                        else:
                            msg = (
                                f"'{it.name}' likely overflows its box: about {result['needed_in']} in of "
                                f"text in {result['available_in']} in of usable height ({result['lines']} est. lines)."
                            )
                        _finding(
                            findings,
                            "text-overflow-risk",
                            "P1",
                            slide_no,
                            msg,
                            shape=it.name,
                            evidence=result,
                            suggestion="Shorten the copy, widen/enlarge the box, or confirm with a rendered slide and reflow.",
                        )

                # ---- tiny text
                if enabled("tiny-text") and runs:
                    non_ws = [r for r in runs if _strip_ws(r.text)]
                    if non_ws:
                        sample_text = _strip_ws("".join(r.text for r in non_ws))
                        if _NUMBER_ONLY.fullmatch(sample_text):
                            pass
                        else:
                            min_size = min(r.size for r in non_ws)
                            fine = chrome
                            hard = 7.5 if fine else 11.0
                            soft = 9.0 if fine else 14.0
                            if min_size < hard - 0.01:
                                sev = "P1"
                                why = f"below the {hard:g}pt floor for {'captions and fine print' if fine else 'projected body text'}"
                            elif min_size < soft - 0.01:
                                sev = "P2"
                                why = f"below the comfortable {soft:g}pt floor for {'fine print' if fine else 'projected body text'}"
                            else:
                                sev = None
                            if sev:
                                tiny_hits.append(
                                    {
                                        "name": it.name,
                                        "severity": sev,
                                        "size": min_size,
                                        "fine": fine,
                                        "chars": len(sample_text),
                                        "text": _one_line(sample_text, 44),
                                        "why": why,
                                    }
                                )

                # fonts and colours
                for r in runs:
                    if not _strip_ws(r.text):
                        continue
                    for f in (r.font, r.east_asian_font):
                        if f and f.strip():
                            deck_fonts.add(f.strip())
                            slide_fonts.add(f.strip())
                    if r.color:
                        text_colors[r.color] += len(_strip_ws(r.text))

            # ---- contrast (one aggregate finding per shape)
            if enabled("low-contrast") and it.kind == "text" and not chrome:
                hex_bg = _background_for(it, [x for x in items if x.z < it.z], slide, palette)
                if hex_bg is not None:
                    worst = None
                    counted = 0
                    for r in all_runs:
                        if not r.color or not _strip_ws(r.text):
                            continue
                        ratio = contrast_ratio(r.color, hex_bg)
                        large = r.size >= 18.0 or (r.size >= 14.0 and r.bold)
                        required = 3.0 if large else 4.5
                        if ratio + 1e-6 < required:
                            counted += 1
                            if worst is None or ratio < worst[0]:
                                worst = (ratio, required, r.color, r.size)
                    if worst is not None:
                        ratio, required, fg, size = worst
                        sev = "P1" if ratio < required * 0.8 else "P2"
                        _finding(
                            findings,
                            "low-contrast",
                            sev,
                            slide_no,
                            f"'{it.name}' text is {_one_line(fg + ' on ' + hex_bg, 30)}: contrast {ratio:.2f}:1, "
                            f"below the {required:g}:1 WCAG AA minimum for {size:g}pt text.",
                            shape=it.name,
                            evidence={
                                "ratio": round(ratio, 2),
                                "required": required,
                                "foreground": fg,
                                "background": hex_bg,
                                "size_pt": size,
                                "runs_affected": counted,
                                "note": "Background is inferred from the nearest solid fill or slide background; gradients and pictures are skipped.",
                            },
                            suggestion="Darken the text or lighten the surface until the ratio clears the threshold; do not rely on size alone for normal-weight body copy.",
                        )

            if not chrome:
                content_chars += _visual_chars("\n".join(frame_texts))

        total_content_chars += content_chars

        # ---- tiny text (one aggregate finding per slide)
        if tiny_hits:
            tiny_hits.sort(key=lambda h: (h["size"], h["name"]))
            worst = tiny_hits[0]
            p1 = sum(1 for h in tiny_hits if h["severity"] == "P1")
            sev = "P1" if p1 else "P2"
            _finding(
                findings,
                "tiny-text",
                sev,
                slide_no,
                f"{len(tiny_hits)} text frame(s) fall below the type floor; smallest is {worst['size']:g}pt "
                f"in '{worst['name']}': \"{worst['text']}\".",
                shape=worst["name"],
                evidence={
                    "frames_flagged": len(tiny_hits),
                    "p1_lines": p1,
                    "p2_lines": len(tiny_hits) - p1,
                    "thresholds_pt": {"body_hard": 11, "body_comfortable": 14, "fine_print_hard": 7.5, "fine_print_comfortable": 9},
                    "violations": [
                        {"shape": h["name"], "size_pt": h["size"], "level": h["severity"], "fine_print": h["fine"], "text": h["text"]}
                        for h in tiny_hits
                    ],
                },
                suggestion="Raise the smallest type first; shorten copy, widen boxes, or split the slide instead of shrinking type to fit.",
            )

        # ---- wall of text (slide-level)
        if enabled("wall-of-text"):
            severity = None
            if content_chars > 480 or longest_paragraph > 180 or content_paragraphs > 24:
                severity = "P1"
            elif content_chars > 300 or content_paragraphs > 14 or longest_paragraph > 110:
                severity = "P2"
            if severity:
                detail = (
                    f"Slide reads heavy: {content_chars} visible characters in {content_paragraphs} paragraphs"
                    + (f", longest paragraph {longest_paragraph} chars" if longest_paragraph else "")
                    + "."
                )
                _finding(
                    findings,
                    "wall-of-text",
                    severity,
                    slide_no,
                    detail,
                    evidence={
                        "visible_chars": content_chars,
                        "paragraphs": content_paragraphs,
                        "longest_paragraph_chars": longest_paragraph,
                        "soft_budget_chars": 280,
                    },
                    suggestion="Split the slide, cut to one claim, move support to speaker notes or an appendix, and let one visual carry the evidence.",
                )

        # ---- placeholder copy (slide-level aggregation)
        if enabled("placeholder-text"):
            hits = []
            for it in text_items:
                for tf in iter_text_frames(it):
                    m = _PLACEHOLDER_RE.search(tf.text or "")
                    if m:
                        hits.append((it.name, m.group(0), _one_line(tf.text, 60)))
            if hits:
                sev = "P1" if any(h[1].lower().startswith(("lorem", "click", "单击", "点击")) for h in hits) else "P2"
                _finding(
                    findings,
                    "placeholder-text",
                    sev,
                    slide_no,
                    f"{len(hits)} text frame(s) still contain template or placeholder copy, e.g. \"{hits[0][1]}\".",
                    shape=hits[0][0],
                    evidence={"hits": [{"shape": n, "match": m, "text": t} for n, m, t in hits]},
                    suggestion="Replace placeholder copy with real content from the brief, or remove the placeholder.",
                )

        # ---- pictures
        pictures = [it for it in items if it.kind == "picture"]
        total_pictures += len(pictures)
        if enabled("image-alt-missing") and pictures:
            missing = [it for it in pictures if not _has_meaningful_alt(it)]
            if missing:
                _finding(
                    findings,
                    "image-alt-missing",
                    "P2",
                    slide_no,
                    f"{len(missing)} picture(s) have no alt text: {', '.join(repr(m.name) for m in missing[:4])}"
                    + ("..." if len(missing) > 4 else ""),
                    shape=missing[0].name,
                    evidence={"missing": len(missing), "shapes": [m.name for m in missing]},
                    suggestion="Add a short description of what the picture shows (or mark it decorative); use the shape's Alt Text field.",
                )
        if enabled("image-low-resolution"):
            for it in pictures:
                try:
                    px_w, px_h = it.shape.image.size
                except Exception:
                    continue
                if not px_w or not px_h or it.width <= 0 or it.height <= 0:
                    continue
                ppi = min(px_w / it.width, px_h / it.height)
                if ppi < 110:
                    sev = "P1" if ppi < 72 else "P2"
                    _finding(
                        findings,
                        "image-low-resolution",
                        sev,
                        slide_no,
                        f"'{it.name}' is displayed at {ppi:.0f} ppi ({px_w}x{px_h}px in {it.width:.2f}x{it.height:.2f} in); it may look soft.",
                        shape=it.name,
                        evidence={"ppi": round(ppi, 1), "pixels": [int(px_w), int(px_h)], "display_in": [round(it.width, 2), round(it.height, 2)]},
                        suggestion="Use a higher-resolution source image or display it smaller.",
                    )

        # ---- empty slide
        if enabled("empty-slide"):
            any_text = any(_strip_ws(tf.text or "") for it in text_items for tf in iter_text_frames(it))
            has_visual = any(it.kind in ("picture", "chart", "table") for it in items) or any_text
            if not has_visual and not _strip_ws(slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""):
                _finding(
                    findings,
                    "empty-slide",
                    "P1",
                    slide_no,
                    "Slide has no visible text, picture, chart, or table.",
                    suggestion="Fill it with the intended content, merge it into a neighbour, or remove it.",
                )

        slide_metrics.append(
            {
                "slide": slide_no,
                "title": title,
                "visible_chars": content_chars,
                "paragraphs": content_paragraphs,
                "longest_paragraph_chars": longest_paragraph,
                "fonts": sorted(slide_fonts),
                "shapes": len(items),
                "pictures": len(pictures),
                "has_notes": bool(slide.has_notes_slide and _strip_ws(slide.notes_slide.notes_text_frame.text or "")),
            }
        )

    # ---- deck-level checks
    if enabled("font-sprawl") and len(deck_fonts) > 3:
        _finding(
            findings,
            "font-sprawl",
            "P2",
            0,
            f"Deck uses {len(deck_fonts)} font families: {', '.join(sorted(deck_fonts))}.",
            evidence={"families": sorted(deck_fonts), "count": len(deck_fonts)},
            suggestion="Choose one display face and one text face (two families total, three at most) and map every run to them.",
        )

    order = lambda f: (f["slide"] if f["slide"] is not None else 0, SEVERITY_ORDER.get(f["severity"], 9), f["rule"], f.get("shape") or "")
    findings.sort(key=order)

    by_severity = Counter(f["severity"] for f in findings)
    by_rule = Counter(f["rule"] for f in findings)
    slide_count = len(prs.slides)
    result = {
        "tool": "impeccable-slides",
        "version": VERSION,
        "file": str(Path(pptx_path).resolve()),
        "deck": {
            "slides": slide_count,
            "width_in": round(slide_w, 2),
            "height_in": round(slide_h, 2),
            "aspect": "16:9" if abs(slide_w / slide_h - 16 / 9) < 0.02 else f"{slide_w / slide_h:.2f}:1",
        },
        "summary": {
            "findings": len(findings),
            "by_severity": {k: by_severity.get(k, 0) for k in ("P0", "P1", "P2", "P3")},
            "by_rule": dict(sorted(by_rule.items())),
            "slides_with_findings": len({f["slide"] for f in findings if f["slide"]}),
        },
        "findings": findings,
        "metrics": {
            "content_chars": total_content_chars,
            "pictures": total_pictures,
            "fonts": sorted(deck_fonts),
            "text_colors": [{"hex": h, "chars": n} for h, n in text_colors.most_common(16)],
            "slides": slide_metrics,
        },
    }
    return result


# --------------------------------------------------------------------------
# outline
# --------------------------------------------------------------------------


def outline_deck(pptx_path: str) -> dict[str, Any]:
    from pptx import Presentation

    prs = Presentation(pptx_path)
    palette = _load_theme_palette(pptx_path)
    slides = []
    for i, slide in enumerate(prs.slides, 1):
        items = flatten_items(slide)
        frames = []
        for it in items:
            if it.kind not in ("text", "table"):
                continue
            for tf in iter_text_frames(it):
                lines = [re.sub(r"\s+", " ", ln).strip() for ln in tf.text.splitlines()]
                lines = [ln for ln in lines if ln]
                if lines:
                    frames.append({"shape": it.name, "lines": lines})
        notes = ""
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text or ""
        slides.append(
            {
                "slide": i,
                "title": _slide_title(slide, items, palette),
                "frames": frames,
                "notes": notes.strip(),
            }
        )
    return {"tool": "impeccable-slides", "version": VERSION, "file": str(Path(pptx_path).resolve()), "slides": slides}


def format_outline(data: dict[str, Any]) -> str:
    out = [f"{Path(data['file']).name}  ({len(data['slides'])} slides)"]
    for s in data["slides"]:
        title = s["title"] or "(untitled)"
        out.append("")
        out.append(f"{s['slide']:>2}. {title}")
        for fr in s["frames"]:
            text = " / ".join(fr["lines"])
            if len(text) > 220:
                text = text[:219] + "…"
            out.append(f"    [{fr['shape']}] {text}")
        if s.get("notes"):
            n = s["notes"].replace("\n", " ")
            out.append(f"    notes: {n[:200]}" + ("…" if len(n) > 200 else ""))
    return "\n".join(out)


# --------------------------------------------------------------------------
# text report
# --------------------------------------------------------------------------


def format_report(result: dict[str, Any], min_severity: str = "P3") -> str:
    deck = result["deck"]
    lines = [
        f"{Path(result['file']).name} — {deck['slides']} slides, {deck['width_in']} x {deck['height_in']} in ({deck['aspect']})"
    ]
    summary = result["summary"]
    shown = [f for f in result["findings"] if SEVERITY_ORDER.get(f["severity"], 9) <= SEVERITY_ORDER.get(min_severity, 9)]
    if not shown:
        lines.append("No findings at this severity. Rules only measure the visible mechanics; taste still needs a human eye.")
        return "\n".join(lines)
    by_sev = Counter(f["severity"] for f in shown)
    lines.append(
        f"{len(shown)} findings — " + "  ".join(f"{k}: {by_sev[k]}" for k in ("P0", "P1", "P2", "P3") if by_sev.get(k))
    )

    deck_level = [f for f in shown if not f["slide"]]
    for f in deck_level:
        lines.append(f"\n[DECK] {f['severity']} {f['rule']}: {f['message']}")
        if f.get("suggestion"):
            lines.append(f"      fix: {f['suggestion']}")

    current_slide = None
    for f in shown:
        if not f["slide"]:
            continue
        if f["slide"] != current_slide:
            current_slide = f["slide"]
            metrics = next((m for m in result["metrics"]["slides"] if m["slide"] == current_slide), None)
            title = f" — {metrics['title']}" if metrics and metrics.get("title") else ""
            lines.append(f"\nSlide {current_slide}{title}")
        shape = f" <{f['shape']}>" if f.get("shape") else ""
        lines.append(f"  {f['severity']} {f['rule']}{shape}: {f['message']}")
        if f.get("suggestion"):
            lines.append(f"      fix: {f['suggestion']}")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def _parse_list(values: list[str] | None) -> set[str] | None:
    if not values:
        return None
    out: set[str] = set()
    for value in values:
        for part in value.split(","):
            part = part.strip()
            if part:
                out.add(part)
    return out or None


def _emit(data: dict[str, Any], as_json: bool) -> None:
    if as_json:
        text = json.dumps(data, ensure_ascii=False, indent=2)
    else:
        text = format_report(data, getattr(_emit, "min_severity", "P3"))
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except Exception:
        pass
    print(text)


def cmd_check(args: argparse.Namespace) -> int:
    only = _parse_list(args.only)
    exclude = _parse_list(args.exclude)
    if only:
        unknown = sorted(only - set(RULES))
        if unknown:
            sys.stderr.write(f"Unknown rule(s): {', '.join(unknown)}. Run 'rules' to list them.\n")
            return 1
    if exclude:
        unknown = sorted(exclude - set(RULES))
        if unknown:
            sys.stderr.write(f"Unknown rule(s): {', '.join(unknown)}. Run 'rules' to list them.\n")
            return 1
    min_sev = args.min_severity
    _emit.min_severity = min_sev
    exit_code = 0
    for path in args.files:
        if not Path(path).exists():
            sys.stderr.write(f"File not found: {path}\n")
            return 1
        if Path(path).suffix.lower() != ".pptx":
            sys.stderr.write(f"Not a .pptx file: {path}\n")
            return 1
        try:
            result = check_deck(path, only=only, exclude=exclude)
        except Exception as exc:
            sys.stderr.write(f"Could not check {path}: {exc}\n")
            return 1
        shown = [f for f in result["findings"] if SEVERITY_ORDER.get(f["severity"], 9) <= SEVERITY_ORDER.get(min_sev, 9)]
        if args.json:
            _emit(result, True)
        else:
            print(format_report(result, min_sev))
        if shown:
            exit_code = 2
    return exit_code


def cmd_outline(args: argparse.Namespace) -> int:
    try:
        data = outline_deck(args.file)
    except Exception as exc:
        sys.stderr.write(f"Could not read {args.file}: {exc}\n")
        return 1
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(format_outline(data))
    return 0


def cmd_rules(_: argparse.Namespace) -> int:
    print(f"impeccable-slides {VERSION} — rules\n")
    for rule, (sev, desc) in RULES.items():
        print(f"{rule:<24} {sev}  {desc}")
    print("\nSeverity: P0 blocking · P1 should fix · P2 polish/consistency · P3 optional.")
    print("Text overflow is an estimate from font sizes and box geometry; render the slide to confirm.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="slides.py",
        description="impeccable-slides: deterministic design checks for PowerPoint decks.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="check one or more .pptx files")
    p_check.add_argument("files", nargs="+", metavar="deck.pptx")
    p_check.add_argument("--json", action="store_true", help="machine-readable report")
    p_check.add_argument("--only", action="append", help="comma-separated rule ids to run")
    p_check.add_argument("--exclude", action="append", help="comma-separated rule ids to skip")
    p_check.add_argument("--min-severity", choices=["P0", "P1", "P2", "P3"], default="P3", help="lowest severity shown")
    p_check.set_defaults(func=cmd_check)

    p_outline = sub.add_parser("outline", help="dump slide titles, text, and notes for review")
    p_outline.add_argument("file", metavar="deck.pptx")
    p_outline.add_argument("--json", action="store_true")
    p_outline.set_defaults(func=cmd_outline)

    p_rules = sub.add_parser("rules", help="list the deterministic rules")
    p_rules.set_defaults(func=cmd_rules)
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        import pptx  # noqa: F401
    except Exception:
        sys.stderr.write(
            "impeccable-slides needs python-pptx and Pillow.\n"
            "Install with: python -m pip install python-pptx Pillow\n"
        )
        return 1
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
