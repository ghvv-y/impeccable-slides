# colorize — give the deck a deliberate palette

Use when a deck is grey and timid, has no colour roles, or uses arbitrary colours
without meaning. This is a colour-system command, not a licence for rainbows.

## Start from the subject and constraints

- Check for a brand, school, team, or event palette. If pinned, keep it and
  build tints/tones from it; never replace brand colours casually.
- No brand? Derive a direction from the material: the green of a carbon report,
  the warm rust of a family guesthouse, the deep navy of an engineering firm.
  Choose 2–4 candidate directions, pick one with a reason, record it in
  `DESIGN.md`.
- Audience and venue: projectors wash out pale pastels and low-contrast colour;
  printed handouts need lighter grounds. Prefer strong contrast.

## Define roles, then pick values

At minimum:

| Role | Purpose | Notes |
|---|---|---|
| Ground | Large quiet surface | White/off-white or deep ink; avoid a different ground per slide without reason |
| Ink | Primary text | Highest contrast with ground; not pure black on mid colours |
| Secondary ink | Captions, metadata | AA still applies; do not make it 60% grey at 10 pt |
| Accent | The one thing that matters | Used for one key number, mark, or call to action; sits on ground with adequate contrast |
| Support | Tints/rules/bands | Tints of accent/ground, used for grouping not decoration |

- Make palette swatches as real hex values with roles. Check contrast using the
  WCAG formula (4.5:1 normal, 3:1 for large text).
- Tints for large fills can be light; text on them must still clear AA. Avoid
  grey text on a coloured surface unless the contrast is verified.
- Data colours: one accent for the story series, a neutral ramp for the rest; a
  colourblind-safe qualitative palette if categories are numerous. Label series
  directly instead of relying on the legend.
- If you keep the existing palette, do not add a new accent; first remove
  redundant colours and re-use roles.

## Apply it

- With `python-pptx`, update `font.color.rgb` / `shape.fill.fore_color.rgb` /
  line colours with `RGBColor.from_string("RRGGBB")`. Theme-colour runs need
  the theme changed or the run explicitly re-coloured.
- Keep the colour use consistent: same role → same hex across the deck. Define
  it in `DESIGN.md`.
- Contrast check: after edits run `slides.py check --json`, and look at
  `low-contrast` findings. Verify on the render — contrast on the image may
  differ if the background is a gradient or picture (checker skips those).
- Prefer one bold colour field to a gradient. Avoid "purple-blue gradient on
  white" and a different neon colour per slide; those read as generic AI output.
- Do not colour the whole sentence for emphasis; accent one number or phrase.
- For photos, a consistent treatment (clean colour, or one duotone of the
  palette) can tie images to the system without hiding their content.

## Verify

Render the changed slides. Look for: loud areas balanced by quiet ones; clear
focal point; text legible on every background; colour not carrying meaning
alone. Re-check contrast and report the palette roles you defined and why.
