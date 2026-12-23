# document — capture the visual system in DESIGN.md

Run before changing an existing deck, or when a visual language must stay
consistent across a new one. Document what is actually there; do not redesign
under this command.

## Inspect the deck

1. `slides.py outline <deck.pptx> --json` for titles, text, language.
2. `slides.py check <deck.pptx> --json` for fonts, text colours, sizes,
   margins, and problems that may be constraints rather than choices.
3. Render representative slides (title, divider, dense content, data, chart,
   table, closing) and actually look at them.
4. With `python-pptx`, inspect slide size, positions/margins, font names and
   sizes on title/body/captions, fill colours, theme colours, shape styles,
   and the footer/page-number system.

## Write `DESIGN.md` in the project root

```markdown
# DESIGN.md — <deck / brand name>

## Canvas and grid
- Slide size: 13.333 x 7.5 in (16:9)
- Margins / content column bounds:
- Title baseline / body top / footer zone:
- Spacing rhythm (common gaps and padding):

## Palette (roles, not just swatches)
- Ground: #...... (where it is used)
- Ink: #...... (primary text)
- Secondary ink: #...... (captions, meta)
- Accent: #...... (its job)
- Support fills / rules:
- Contrast notes:

## Type
- Display: <family>, weights, sizes, letter-spacing
- Body: <family>, sizes, line spacing
- Captions/sources: size and colour
- East Asian / Latin pairing rules:
- Numbers and data labels:

## Components (repeat on purpose)
- Title block, eyebrow/kicker, footer, page number
- Card / callout / quote / data highlight / table / chart styling
- Photo treatment and crop style
- Divider and closing slide pattern

## Voice
- Headline style and length; tone; language; punctuation; how sources are shown:

## Do / Don't
- Fixed constraints (template, brand, required marks):
- Things that are incidental and safe to change:
- Known exceptions:

## Last updated
```

## Quality bar

- Write only what the evidence supports. If the deck has no consistent system
  yet, say so and list its current defaults as "incumbent"; do not fabricate a
  brand system.
- Roles matter more than raw hex lists. "The green is an accent used for one
  key number", not "green used in several places".
- Record exceptions explicitly (e.g. "closing slide intentionally inverts the
  ground; keep it").
- Brand/template files are authoritative over taste. Do not "correct" a locked
  brand colour simply because it is common.
- Share a short summary with the user; on an existing deck continue to
  `critique`, `audit`, or the requested refinement. `DESIGN.md` should be kept
  in the project so later passes remain on-brand.
