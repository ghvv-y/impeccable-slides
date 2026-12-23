"""Regression tests for impeccable-slides' deterministic checker.

Run with the DSH bundled Python (which includes python-pptx):

    <bundled-python> -m unittest discover -s tests -v
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import slides  # noqa: E402

from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import MSO_AUTO_SIZE  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402


def _new_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def _blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def _text(slide, text, left, top, width, height, size=24, color=None, font=None, bold=False):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        if color is not None:
            run.font.color.rgb = RGBColor.from_string(color)
        if font is not None:
            run.font.name = font
    return box


def _rules(result):
    return {f["rule"] for f in result["findings"]}


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def save(self, prs, name="deck.pptx"):
        path = self.tmp / name
        prs.save(str(path))
        return str(path)

    def test_clean_deck_has_no_findings(self):
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "Quarterly results", 0.8, 0.6, 11.0, 1.0, size=36)
        _text(s, "Revenue grew 18 percent year over year.", 0.8, 2.0, 11.0, 1.0, size=24, color="222222")
        result = slides.check_deck(self.save(prs))
        self.assertEqual(result["findings"], [], msg=[(f["rule"], f["message"]) for f in result["findings"]])
        self.assertEqual(result["summary"]["findings"], 0)

    def test_off_canvas_text_is_p0(self):
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "This textbox runs off the right edge", 11.5, 2.0, 4.0, 1.0, size=24)
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "off-canvas"]
        self.assertTrue(hits)
        self.assertEqual(hits[0]["severity"], "P0")
        self.assertIn("right by", hits[0]["message"])
        self.assertNotIn("right by -", hits[0]["message"])

    def test_tiny_text_tiers_and_fine_print(self):
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "Headline", 0.8, 0.5, 11.0, 0.8, size=32)
        _text(s, "body copy", 0.8, 2.0, 4.0, 0.6, size=12)
        footer = _text(s, "Source: internal survey", 0.8, 7.05, 8.0, 0.28, size=9)
        footer.name = "footer"
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "tiny-text"]
        self.assertEqual(len(hits), 1, msg=[f["message"] for f in hits])
        self.assertEqual(hits[0]["severity"], "P2")  # 12pt is below comfortable floor, not hard floor
        self.assertEqual(hits[0]["evidence"]["violations"][0]["size_pt"], 12.0)

    def test_tiny_text_hard_failure_is_p1(self):
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "body copy that is too small", 0.8, 2.0, 4.0, 0.5, size=9)
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "tiny-text"]
        self.assertEqual(hits[0]["severity"], "P1")

    def test_low_contrast(self):
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "Grey text on white", 0.8, 2.0, 6.0, 0.7, size=16, color="888888")
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "low-contrast"]
        self.assertTrue(hits)
        self.assertEqual(hits[0]["evidence"]["background"], "#FFFFFF")
        self.assertLess(hits[0]["evidence"]["ratio"], 4.5)

    def test_contrast_passes_on_black_and_white(self):
        prs = _new_deck()
        s = _blank(prs)
        box = _text(s, "White on dark green", 0.8, 2.0, 6.0, 0.8, size=24, color="FFFFFF")
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor(0x0B, 0x3B, 0x2A)
        result = slides.check_deck(self.save(prs))
        self.assertFalse([f for f in result["findings"] if f["rule"] == "low-contrast"])

    def test_wall_of_text(self):
        prs = _new_deck()
        s = _blank(prs)
        body = "\n".join("This paragraph carries another supporting detail for the speaker." for _ in range(16))
        _text(s, "A slide with far too many paragraphs", 0.8, 0.5, 11.7, 0.9, size=28)
        _text(s, body, 0.8, 1.8, 11.7, 5.0, size=16)
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "wall-of-text"]
        self.assertTrue(hits)
        self.assertGreaterEqual(hits[0]["evidence"]["paragraphs"], 15)

    def test_placeholder_copy(self):
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "Lorem ipsum dolor sit amet", 0.8, 2.0, 8.0, 0.8, size=24)
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "placeholder-text"]
        self.assertTrue(hits)
        self.assertEqual(hits[0]["severity"], "P1")

    def test_empty_slide(self):
        prs = _new_deck()
        _blank(prs)
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "empty-slide"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["slide"], 1)

    def test_font_sprawl(self):
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "One face", 0.8, 0.6, 4.0, 0.8, size=28, font="Arial")
        _text(s, "Two face", 0.8, 1.8, 4.0, 0.8, size=24, font="Georgia")
        _text(s, "Three face", 0.8, 3.0, 4.0, 0.8, size=24, font="Verdana")
        _text(s, "Four face", 0.8, 4.2, 4.0, 0.8, size=24, font="Tahoma")
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "font-sprawl"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["evidence"]["count"], 4)

    def test_overflow_estimate_flags_crowded_box(self):
        prs = _new_deck()
        s = _blank(prs)
        box = s.shapes.add_textbox(Inches(1.0), Inches(1.0), Inches(3.0), Inches(0.45))
        box.text_frame.word_wrap = True
        box.text_frame.auto_size = MSO_AUTO_SIZE.NONE
        p = box.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = "This sentence is far too long to fit in one thin line of the text box and must wrap over several lines."
        run.font.size = Pt(24)
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "text-overflow-risk"]
        self.assertTrue(hits, msg=result["findings"])
        self.assertEqual(hits[0]["severity"], "P1")

    def test_picture_alt_and_low_resolution(self):
        from PIL import Image

        img_path = self.tmp / "tiny.png"
        Image.new("RGB", (40, 40), (20, 120, 90)).save(str(img_path))
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "A picture slide", 0.8, 0.5, 8.0, 0.9, size=32)
        s.shapes.add_picture(str(img_path), Inches(1.0), Inches(2.0), width=Inches(2.0))
        result = slides.check_deck(self.save(prs))
        rules = _rules(result)
        self.assertIn("image-alt-missing", rules)
        self.assertIn("image-low-resolution", rules)
        low = next(f for f in result["findings"] if f["rule"] == "image-low-resolution")
        self.assertEqual(low["severity"], "P1")  # 40px / 2in = 20 ppi

    def test_only_and_exclude_filters(self):
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "A heading", 0.8, 0.5, 6.0, 0.8, size=32)
        _text(s, "Too small", 0.8, 2.0, 4.0, 0.5, size=9)
        path = self.save(prs)
        self.assertIn("tiny-text", _rules(slides.check_deck(path)))
        self.assertNotIn("tiny-text", _rules(slides.check_deck(path, only={"empty-slide"})))
        self.assertNotIn("tiny-text", _rules(slides.check_deck(path, exclude={"tiny-text"})))

    def test_outline_returns_titles_and_text(self):
        prs = _new_deck()
        s = _blank(prs)
        _text(s, "Opening headline", 0.8, 0.5, 8.0, 0.9, size=32)
        _text(s, "First point\nSecond point", 0.8, 2.0, 8.0, 1.0, size=22)
        s.notes_slide.notes_text_frame.text = "Remind the audience of the core question."
        data = slides.outline_deck(self.save(prs))
        self.assertEqual(len(data["slides"]), 1)
        self.assertIn("First point", str(data["slides"][0]["frames"]))
        self.assertIn("core question", data["slides"][0]["notes"])

    def test_wcag_contrast_math(self):
        self.assertAlmostEqual(slides.contrast_ratio("#000000", "#FFFFFF"), 21.0, places=1)
        self.assertAlmostEqual(slides.contrast_ratio("#FFFFFF", "#FFFFFF"), 1.0, places=1)
        self.assertGreater(slides.contrast_ratio("#000000", "#FFFF00"), 15.0)

    def test_verify_text_height_estimate_is_deterministic(self):
        prs = _new_deck()
        s = _blank(prs)
        box = s.shapes.add_textbox(Inches(1.0), Inches(1.0), Inches(6.0), Inches(0.5))
        box.text_frame.word_wrap = True
        box.text_frame.auto_size = MSO_AUTO_SIZE.NONE
        run = box.text_frame.paragraphs[0].add_run()
        run.text = "A short line"
        run.font.size = Pt(18)
        a = slides._estimate_tf(box.text_frame, 6.0, 0.5)
        b = slides._estimate_tf(box.text_frame, 6.0, 0.5)
        self.assertEqual(a, b)
        self.assertEqual(a["status"], "ok")

    def test_grouped_shapes_are_flattened(self):
        prs = _new_deck()
        s = _blank(prs)
        grp = s.shapes.add_group_shape()
        inner = grp.shapes.add_textbox(Inches(11.0), Inches(2.0), Inches(4.0), Inches(0.8))
        run = inner.text_frame.paragraphs[0].add_run()
        run.text = "Grouped text off canvas"
        run.font.size = Pt(24)
        result = slides.check_deck(self.save(prs))
        hits = [f for f in result["findings"] if f["rule"] == "off-canvas"]
        self.assertTrue(hits, msg=result["findings"])
        self.assertEqual(hits[0]["severity"], "P0")
        self.assertIn("right by", hits[0]["message"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
