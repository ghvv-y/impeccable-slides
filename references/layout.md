# layout — grid, alignment, spacing, balance

Use when slides feel off: margins drift, boxes collide or nearly touch, things
are almost aligned, or every slide is a stretched copy of one template.

## A reference grid for 16:9

- Canvas 13.333 × 7.5 in. Set side margins 0.6–0.9 in; top margin 0.4–0.7 in.
  Content column edges should be the same on every content slide.
- Zones: title band (top ~0.6–1.6 in), main content (1.9–6.3 in), footer band
  (around 6.9–7.2 in). Keep footer/page number in one consistent position.
- A simple 12-column grid with a 0.15–0.2 in gutter gives three or four equal
  cards without overflow. Calculate column width: `(content_width − gaps) / n`.
- Spacing scale: 4pt/8pt or in inches 0.08 / 0.16 / 0.24 / 0.32 / 0.48. Reuse
  gaps rather than eyeballing every card.
- Card padding: 0.25–0.4 in sides, 0.2–0.35 in top/bottom. One container level;
  avoid rounded box in rounded box in coloured panel.

## Diagnose by looking

Render the slides. Look for:

- text or a container crossing the slide edge or its safe margin;
- left edges that differ by a few points; tops of peer cards not aligned;
- gaps that are almost equal (0.22 vs 0.27 in) — unify them;
- crowded labels touching a border, or an orphaned footer;
- things stretched wide because the content is thin (set a readable max width);
- an ocean of identical cards with no focal point — vary the skeleton;
- optical imbalance: a heavy cluster bottom-right with dead space elsewhere.

`slides.py check` reports `off-canvas` and estimated overflow. It does **not**
report general alignment drift; that is your visual inspection.

## Fixes that preserve content

- **Reflow before shrinking**: adjust column widths and gaps; set exact x
  positions from the grid (`Inches(0.85 + i*(col + gap))`); resize boxes to
  share the line. Only after that shorten copy or raise sizes.
- **Overflow from four cards**: recalc 4 equal columns within the content width
  instead of letting the fourth slide off the canvas. Snapshot the before/after
  slide to confirm every label is visible.
- **Vertical rhythm**: align tops and baselines of same-level labels; put
  supporting copy on a consistent vertical offset from its headline; distribute
  leftover space at the bottom, not by adding arbitrary gaps inside groups.
- **Tables**: let them span the content column; shorten column headers; keep
  numeric columns right-aligned; row height enough for font at 14–16 pt.
- **Images**: preserve aspect ratio; crop for the composition; align edges to
  grid; let the one important image be large/full-bleed.
- **Whitespace**: remove needless frames, rules, and background cards to create
  air. Prefer removing decoration to adding another element to balance.
- **Rounded corners/shadows**: pick one consistent treatment (or none); subtle
  shadows on every card are not hierarchy.
- **Safe margins**: leave at least ~0.4 in from any edge for content that must
  survive projectors, PDF crops, and print. Full-bleed imagery is fine when
  intentional; do not put text at the bleeding edge.

## Balance and emphasis

- Choose one focal element: a bold claim, hero number, or image. Secondary
  elements should be quieter, not equally emphatic.
- Asymmetric compositions are allowed; document grids are not the only layout.
  But make the asymmetry deliberate and repeatable, not a mistake.
- On a dense slide, give the eye a clear entry point and a shorter path than
  the text; use grouping, spacing, and one accent — not more boxes.
- Check at the end with the title/body/footer overlays: any drift is visible at
  full slide size in a second.

After moving shapes, re-render and run `slides.py check`. Report dimensions or
grid rule if you want `DESIGN.md` updated.
