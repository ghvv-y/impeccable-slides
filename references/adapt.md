# adapt — change the venue, size, or format

Use when the deck must work in another aspect ratio, on a projector vs. a
handout, for a different screen, or as a print/PDF deliverable. Adaptation
preserves content truth while changing the layout for the new condition.

## Choose by venue

| Condition | What changes |
|---|---|
| Large room / projector, live | 16:9 default; bigger type (titles 36–48 pt, body 20–28 pt); higher contrast; fewer words; avoid subtle grays and 1 px rules; no reliance on animation |
| Laptop / online meeting | 16:9; body 16–22 pt still reads; slightly tighter density acceptable; text may be read, not only heard; keep key message top-left |
| Read later / email PDF | Self-contained slides; headline + evidence + source; slightly denser but still hierarchical; notes can carry nuance; export quality checked |
| Printed handout | Light background, dark text; or a dedicated handout variant (2–4 slides per page); avoid big pure-black fills to save ink; ensure captions ≥9 pt print |
| Mobile/social crop | 16:9 does not fit a portrait feed; create a separate 9:16 or square variant with one idea per frame, larger type, no tiny footer — do not just crop slides |

## Aspect ratio

- 16:9 → 4:3: do not stretch. Reflow to narrower content width; reduce four
  cards to two by two or three columns; shorten lines if type otherwise grows
  beyond the budget. Increase top/bottom breathing where height remains.
- 4:3 → 16:9: use horizontal space for contrast (claim left, evidence right),
  not bigger stretches of the same column. Watch images: recrop.
- 16:9 → 9:16/1:1: redesign storyboard; keep one claim and one visual per
  frame; type sizes scale up relative to shorter width. Split dense slides.
- In `python-pptx`, change `prs.slide_width`/`prs.slide_height` deliberately,
  then reposition each shape in inches/EMU. Changing size alone doesn't scale
  shapes automatically. Render every slide after a global geometry change.

## Density and legibility by condition

- Checker floors are for dense documents. For live rooms, do not settle for
  14 pt body; prefer 18–24 pt. Use the deterministic findings as a lower bound:
  on a projector, a P2 "12 pt" can be a real failure in practice.
- Increase contrast and weight of the key message for washed-out rooms. Avoid
  thin hairline type, low-contrast gray captions, or relying on dark/light
  subtlety.
- For recorded screen share, test the PDF/export at the actual meeting window
  size (not only full-screen editor); verify that footnotes are readable if
  they matter. If they don't, move them to notes.
- If a handout is requested, consider producing a second file or a PDF export
  with the right page size; keep the main `.pptx` editable and clearly named.

## Process

1. Confirm the target condition and constraints before changing anything;
   ask if the user did not say. Do not produce three variants unprompted.
2. Copy to a new filename that states the variant (e.g. `name-4x3.pptx`,
   `name-handout.pdf`).
3. Reflow each slide; update `DESIGN.md` with the new canvas and type scale.
4. Render all changed slides at the target size; run `slides.py check --json`
   for off-canvas, overflow, tiny text, contrast. For print/PDF also check pages
   render with all fonts and no content falling off the page.
5. Report what changed and what was only checked as a PDF/render.
