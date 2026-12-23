# typeset — typography and hierarchy

Use when the type feels weak, generic, inconsistent, or too small to read.

## Decide the roles first

A deck needs at most a handful of text roles. Write them in `DESIGN.md`, then
map every run to one.

| Role | Typical size (16:9) | Treatment |
|---|---|---|
| Cover statement | 48–72 pt | Display face, tight leading, few words |
| Slide headline | 30–40 pt | One or two lines, strong weight, contrast against body |
| Section / eyebrow | 11–14 pt | Quiet; may be accent colour, tracked small caps only for Latin |
| Body | 18–24 pt | Regular weight, 1.2 line spacing, 45–75 Latin chars or 18–30 CJK chars per line |
| Data highlight | 36–80 pt | Display or tabular face, one interpretation line under it |
| Caption / source | 9–11 pt | Muted but still AA; never carries core content |

The checker's 14 pt "comfortable" body floor is for dense read-later decks.
For a live room, aim higher: 18–24 pt body, 32 pt+ titles. Do not fix a poor
layout by dropping below 14 pt.

## Choose the faces

- One display face + one text face. If using one family throughout, get
  variety from weight and size, not from a third unrelated font.
- Pick from what the user has licensed/installed or what the brand pins.
  For Chinese: pair a Latin face with a deliberate CJK face (Source Han Sans /
  Noto Sans CJK / HarmonyOS Sans / 思源宋体 for editorial tone); do not let the
  theme fallback decide. Verify the rendered result — a missing font gets
  substituted silently.
- Avoid defaulting to Arial/Calibri/微软雅黑 everywhere just because they are
  present. Conversely, do not install/license a new font without a reason when
  the audience's machine may not have it. Embed fonts in PowerPoint when
  licensing permits for critical decks.
- Use real italic/bold faces, not faux styling. Avoid bold entire paragraphs.

## Apply it in python-pptx

```python
from pptx.util import Pt
from pptx.oxml.ns import qn

def style_run(run, name="Aptos", cjk="微软雅黑", size=20, bold=False, color=None):
    run.font.name = name                 # a:latin
    run.font.size = Pt(size)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set("typeface", cjk if tag == "a:ea" else name)
```

`run.font.name` alone only sets the Latin typeface; Chinese characters keep
using the theme's East Asian font unless `a:ea` is set. If a paragraph holds
multiple runs, update each run. Check theme-level fonts too by inspecting the
rendered slide, not only `run.font.name`.

## Fine-tuning moves

- **Contrast the scale**: make the headline clearly larger than body (at least
  1.6×) and the caption clearly smaller. Avoid three sizes clustered within
  3 pt of each other.
- **Titles**: 1–2 lines. Shorten rather than letting a title wrap to a lonely
  word. For sentence-case Chinese headlines no punctuation is required; stay
  consistent. Left alignment is the default; centre only deliberate covers or
  quotes.
- **Body**: left aligned, ragged right. Do not justify Chinese/Latin mixed
  paragraphs; do not centre bullet lists. Use space between paragraphs instead
  of empty paragraphs.
- **Numbers**: big numbers deserve a display face and tighter tracking; data
  labels and tables want tabular figures so digits line up.
- **Spacing**: line spacing ~1.15–1.3 for body; tighten display sizes slightly
  (0.9–1.0) without letting lines collide. A little extra space before a new
  paragraph is cheaper than separators everywhere.
- **Emphasis**: bold or accent one number or phrase; avoid underlines (reads
  as link) and rainbow highlights. Keep the accent colour for the meaning.

## Verify

Edit, then render at full size. Look for wrapped lines that orphan one
character, boxes that now overflow because the type grew, and mixed CJK/Latin
baselines. Re-run `slides.py check --json` and fix `tiny-text` /
`text-overflow-risk` findings. Report sizes and faces used if you changed the
system, so `DESIGN.md` can be updated.
