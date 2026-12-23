# bolder — make a safe deck visually committed

Use when the deck is correct but flat: thin, evenly weighted, template-like, or
forgetable. Boldness is commitment to the argument, not adding effects.

## Find what deserves scale

- Name the single most important number, word, image, or comparison on the
  slide. Make it 2–4× larger or full-bleed. Demote everything not needed to
  understand it.
- Turn a label-title into a sentence with a point of view. A stronger claim
  with fewer words often does more than any visual effect.
- Replace a wall of support text with one strong piece of evidence (a chart,
  a quote, a screenshot, a photograph) that an audience can feel.

## Moves (choose what fits)

- **Hero number / hero quote**: type dominates 40–60% of the slide; one
  interpretation line beside or below at body size; source in small print.
- **Full-bleed or large image**: a real photograph with a purposeful crop,
  optionally a dark overlay only where text sits. Avoid small stock photos
  floating in card corners.
- **Type contrast**: pair a very large display headline with small crisp body;
  tighten leading on display lines; pick a display face with temperament that
  fits the subject (editorial serif, bold grotesk, engineering mono). Stay
  within the two-family discipline or deliberately choose one expressive face.
- **Asymmetric composition**: shift the claim to one side, give the image or
  empty space most of the canvas. Let one element run large and some padding
  vary. Keep it stable with a clear alignment.
- **Colour field**: use the brand/accent as a large ground or a bold block
  behind white text (check contrast). One strong colour beats rainbow accents.
- **Diagram as a statement**: simplify the key mechanism into one large
  labelled visual (arrow, staircase, loop, before/after). Only labels needed.
- **Section rhythm**: make section dividers loud statements, not boring repeats
  of the title; follow big-colour slides with a quiet white evidence slide.
- **A distinctive motif**: a rule weight, crop, numeral style, stamp, grid, or
  drawn element used sparingly across the deck. One motif, not many.

## Where boldness stops

- Never sacrifice legibility: big type is fine, but keep margins and contrast.
  Small supporting copy at 9 pt is not "bold", it is illegible.
- Do not add neon glows, stock 3D, lens flares, random gradients, particle
  networks, or animations to create energy. They read as decoration.
- Keep factual content, numbers, sources, and any pinned brand constraints.
  Boldness is a visual re-composition, not rewriting the truth.
- Do not turn a whole deck into every slide shouting. Dynamic contrast — loud
  moments beside quiet ones — is what makes bold feel deliberate.

## Implement and verify

Edit with `python-pptx` or your build script, keeping text editable where
practical. Afterward render the changed slides (check text on images for
legibility), run `slides.py check --json`, resolve `off-canvas`,
`text-overflow-risk`, and contrast findings. Compare the before/after meaning:
can a newcomer still get the claim in three seconds? If not, you added
loudness without direction.
