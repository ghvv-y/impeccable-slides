# quieter — remove noise, clarify hierarchy

Use when the deck is loud, cluttered, over-decorated, or exhausting: competing
colours, gradients, emojis, shadows, boxes inside boxes, every slide shouting.
Quiet is not boring; it is confidence through restraint.

## Find the noise

List what competes for attention on a slide: more than one accent colour,
decorative shapes, heavy fills, repeating icons, drop shadows, thick rules,
exclamation marks, bold paragraphs, multiple fonts, clip art, gradients, stock
photos that add no information. Ask which of them carries meaning. Remove the
rest.

## Moves

- **Reduce the palette**: ground + ink + one accent. Demote decorative colour
  to neutral grey or a tint of the ground. Use a large calm area and one
  controlled accent. If the brand pins bright colours, use less area rather
  than abandoning the brand.
- **Reduce containers**: remove card borders, shadows, and filled boxes that
  merely decorate; let text, spacing, and alignment structure the slide. One
  container level is enough. Try a slide with no boxes at all.
- **Flatten decoration**: drop gradients, glows, clip art, 3D, patterns, and
  unnecessary lines. Keep a single thin rule only if it separates real zones.
- **Clip the copy**: shorter headline, fewer bullets, relaxed tracking. Replace
  bold body paragraphs with one bold phrase. Remove emoji and exclamation marks
  unless the brand uses them intentionally.
- **Slow the type system**: fewer sizes (e.g. 40 / 24 / 12), one text face,
  regular body weight. Title size can come down a notch if it was competing
  with body.
- **Give one focal point**: if everything is highlighted, nothing is. Choose
  the idea/number that matters and make the rest secondary (muted colour or
  smaller size). Keep contrast in size and weight, not in more colours.
- **Balance by subtraction**: remove a redundant column or card; use generous
  whitespace around the remaining point. Centered single statement slides can
  offer a breath between denser ones.
- **Images**: prefer one clear image to a collage of small ones; crop close;
  mute its colours to fit the palette only if it stays honest.

## Keep

- Required brand/template elements, accessibility contrast, disclaimers.
- The factual content and the one strong piece of evidence. Quiet means fewer
  competing claims, not weaker proof.
- Variety: an entire deck of identical quiet slides can still be flat; pair
  quiet layouts with one confident statement when appropriate.

## Verify

Render the changed slides. Confirm contrast remained sufficient after muting
colours (`slides.py check --json` for `low-contrast`), and that no text was
removed in a way that changes the claim. Read the deck and see whether the
hierarchy is calmer and clearer — if it only looks emptier without a focal
point, you removed too much or too little.
