# audit — technical quality audit

Use for "check my deck", "find problems", accessibility, export safety, or
before delivering. Audit reports evidence; it does not redesign. If the user
wants both, do audit then load the relevant command.

## Steps

1. Run the deterministic pass with the bundled Python (see `SKILL.md`):

   ```
   "<python>" "<skill-base>/scripts/slides.py" check deck.pptx --json > report.json
   ```

   Exit code 0 = no findings, 2 = findings, 1 = error. `--min-severity P0` limits
   output; `--only rule[,rule]` and `--exclude` focus. Use the JSON's
   `evidence` and `shape` to locate the fix; do not guess slide numbers.
2. **Render the flagged slides and look.** Text overflow is an estimate (only
   for fixed text boxes); confirm clipping, overlap, and orphan lines visually.
   Also scan all slides at least once, since rules only cover what they measure.
3. Run targeted structural checks with `python-pptx` when relevant:
   notes content, charts, reading order (z-order), embedded fonts, speaker
   notes, external vs embedded media, slide count/time.
4. Deliver a short audit: counts by severity, then only meaningful findings by
   slide, each with the message (translated to the user's language), exact
   evidence, and a concrete fix. List what you did not measure.

## Rules and their meaning

| Rule | Severity | What it measures / what to do |
|---|---|---|
| `off-canvas` | P0 for text/pictures/tables/charts, P1 for shapes | Bounding box extends past slide edges by >0.03 in. Move/resize/reflow inside the canvas. Clipped content is missing on screen and in PDF. |
| `text-overflow-risk` | P1 | Estimate says text height/width exceeds fixed text box. Shorten copy, enlarge/reflow box, then render to confirm. Auto-fit frames are skipped by design. |
| `tiny-text` | P1 / P2 | P1: content below 11 pt (fine print below 7.5). P2: below 14 pt content (fine print below 9). Aggregated per slide with every violating shape in evidence. Raise the smallest first; cut rather than shrink. |
| `wall-of-text` | P2 / P1 | P2: >300 visible chars, >14 text paragraphs, or longest paragraph >110 chars (P1 beyond 480 / 24 / 180). Tables count characters but not paragraphs. Split or distil. |
| `low-contrast` | P1 / P2 | WCAG AA failure for a text colour against its nearest solid background/fill: 4.5:1 normal, 3:1 large (18 pt+, or 14 pt+ bold). P1 when below 80% of the requirement. Gradients, pictures, transparency skipped; report background inferred. |
| `font-sprawl` | P2 | More than 3 font families explicitly used in the deck. Map to display + text (+ mono only if needed). Theme-inherited fonts may not be visible to the checker. |
| `image-alt-missing` | P2 | Picture has no meaningful alt text (an empty description, filename such as `photo.png`, or generic `Picture 1` does not count). Add what the picture shows, or mark decorative. |
| `image-low-resolution` | P2 (<110 ppi) / P1 (<72 ppi) | Effective pixel density is below what the displayed size supports. Use a larger source or display smaller. |
| `placeholder-text` | P1 / P2 | Lorem ipsum, "Click to add title", 单击此处添加…, TODO/TBD and similar template copy. P1 for lorem/click-to-add; replace with real content or remove. |
| `empty-slide` | P1 | No visible text, picture, chart, or table (notes do not count for the audience). Fill, merge, or delete. |

The checker is deterministic and local: no LLM, no API key, no network call.
It does not read speaker notes for style, cannot measure font rendering, does
not audit animations/transitions/SmartArt/charts, and cannot judge whether the
argument is true or tasteful. State these limits rather than claiming a clean
bill of health beyond them.

## Typical fixes (python-pptx)

- **Move content inside the canvas**: change `shape.left` / `shape.top` and
  widths in EMU; if four cards overflow, reflow them into the existing margins
  (reduce widths and gaps) rather than shrinking body text below the floor.
- **Overflow**: widen the box or increase height where there is whitespace;
  otherwise cut words. Set `tf.word_wrap = True`; do not rely on autofit to
  silently shrink text. Render after changing.
- **Tiny text**: set `run.font.size = Pt(...)` for each run — paragraph-level
  sizes get overridden by run size. For Chinese glyphs set the east-Asian
  typeface as well, e.g. on the run properties
  `rPr.get_or_add_ea().typeface = "微软雅黑"` (or your chosen family).
- **Contrast**: choose a darker ink or lighter surface; update fills via
  `shape.fill.fore_color.rgb = RGBColor(...)`. Check the worst run, not only
  the first.
- **Alt text**: `shape._element.nvPicPr.cNvPr.set("descr", "描述")` for a
  picture, or use PowerPoint's Alt Text pane. Mark decorative images through
  PowerPoint if your audience's tooling supports it.
- **Placeholders**: replace text in runs; deleting only the run may leave empty
  shapes that still show a fill/border.

After fixes, re-run the same command and re-render every changed slide. Report
the before/after counts, and keep a copy of the original file. Do not edit the
original in place unless the user asked to.

## Output template

```
## Audit — <file> (N slides)
Scope: checker v0.1.0, rendered slides X, structural checks Y.
Result: P0 x · P1 y · P2 z

### Must fix
- Slide 9 — off-canvas: TextBox 27, 28, 29, 31 (text) and block extend
  ~2.07–2.27 in past the right edge. → Reflow the four year cards to fit the
  content grid by 0.85 in; do not shrink the labels below 11 pt.
...
### Should fix / polish
...
### Verified / not covered
- Rendered slides 1, 3, 6, 7, 8, 9 and confirmed ... (or state not verified).
- Not checked: animations, chart text sizes, reading order, notes accuracy.
```

Stay concise: group repetitive findings by rule and slide, list every shape id
in evidence, and never hide a P0 to finish quickly.
