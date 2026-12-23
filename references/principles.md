# Slide craft floor

Read this before editing or building slides. It is the shared standard behind
every command in this skill, adapted for 16:9 PowerPoint decks. The brief and
the audience override any number here.

## 1. The claim before the decoration

A slide exists to change what the audience knows, believes, or does. Write the
job of the slide in one line: "After this slide, the audience will ___."

- The headline is a sentence with a verb and a point of view. "Operating margin
  recovered in Q3" beats "Financial overview" or "Financials".
- A title slide, section divider, and closing slide carry a message too. "谢谢
  聆听" plus a logo is not a closing; say the one thing they should leave with.
- Titles that only label ("Background", "Analysis") force the audience to find
  the point. Read the title sequence alone: it should tell the whole story.
- One slide, one claim. Two claims competing for attention means two slides, or
  one claim moved to notes/appendix.
- If the deck is only being read as a handout, it still needs narrative order,
  not denser paragraphs.

## 2. Density budgets (for a 13.333 x 7.5 in slide)

| Element | Comfortable | Rethink when |
|---|---|---|
| Title | 1–2 lines, 32–46 pt | Over 2 lines or below 28 pt |
| Body | 18–24 pt, 4–6 short bullets or 3 blocks | Under 14 pt or more than ~6 bullets |
| Bullet length | One idea, ideally under ~12 English words or ~18 CJK chars | A paragraph becomes a bullet |
| Total visible copy | A glance (roughly 50–120 CJK chars or 25–45 English words) | Over ~200 chars on a content slide |
| Slides | 1 idea in 30–90 seconds of talk | Denser than the spoken time allows |
| Sources / captions | 9–11 pt, quiet but readable | Under 9 pt; or used for content |

These are guardrails, not quotas. A quote wall or data appendix can exceed them
on purpose; a sparse divider can sit well below. The rule is: if everything on
the slide is equally loud, nothing is.

## 3. Typography that reads at distance

- **Two families at most**: one display face for titles and big numbers, one
  text face for body. A third (mono for code) only if the content needs it.
  Weight within a family is free; unrelated families read as drift.
- **A small, repeating scale**, e.g. 44 / 28 / 20 / 14 pt (title / section /
  body / caption) on 16:9. Reuse them. Do not use eight sizes on one slide.
- **Contrast of weight and size, not colour alone**: the title should be
  visibly heavier/larger than body; captions quieter and smaller.
- **Line length**: Chinese 18–30 characters per line; English 45–75. Shorter
  lines with more air beat full-width paragraphs at 12 pt.
- **Line spacing**: around 1.2× font size for body; tighten display headlines
  slightly, loosen dense labels. Leave paragraph space before/after so bullets
  do not look glued.
- **CJK pairing**: set both the Latin (`a:latin`) and East Asian (`a:ea`)
  typeface via the run properties. A Latin-only `run.font.name` leaves Chinese
  glyphs on the theme's fallback face. Choose a Chinese face intentionally:
  Source Han Sans / Noto Sans CJK / HarmonyOS Sans for screen; Source Han Serif
  or the official serif for editorial/ceremonial. Avoid letting Calibri/Arial
  plus 宋体 be the unexamined default.
- **Do not fake emphasis** by making an entire body paragraph bold. Emphasise a
  number or phrase, or change size/structure. All-caps long lines and letter
  spacing below -0.02em hurt reading.
- **Numbers and units**: tabular figures in tables; same decimal precision and
  unit format throughout; space between number and unit per the style in use.

## 4. Colour with roles

- Define a small system: one dominant ground (usually light or deep ink), one
  text ink, one accent, plus a quiet neutral for secondary text. Accent earns
  attention; if it appears everywhere, it signals nothing.
- **Accessible by default**: WCAG AA needs 4.5:1 for normal text, 3:1 for text
  18 pt+ or 14 pt+ bold. Large thin coloured text still has to be legible on a
  projector washed out by room light. Aim higher than the minimum.
- Use colour for meaning (positive/warning, one highlighted series) and keep it
  off non-informational decoration. Never rely on colour alone to encode data.
- If the brand or template gives a palette, use it and build supporting tints
  from it. Do not replace brand colour with a fashionable gradient. A low-
  contrast brand accent can be used for fills behind large bold text; normal
  body copy may need a darker tint.
- Purple-to-blue gradient on white, neon glow, rainbow chart series, and a new
  loud colour on every slide are signs of an unowned palette. So is beige
  everywhere as a substitute for a decision.

## 5. Layout you can trust

- On 16:9 use a stable margin (commonly 0.6–0.9 in per side) and keep **one
  left alignment axis** for titles and body. The eye notices 0.1 in drift.
- Build a simple grid: 12 columns or three content columns; place cards, images,
  and charts on it. Put space between blocks (0.25–0.5 in) instead of border
  lines around everything.
- Align tops of peer cards; equalise their internal padding; align baselines of
  same-level labels. Keep footer and page number in a consistent position.
- **Layout by content type**, not by a template loop:
  - an assertion + 3 short supports (no boxes needed);
  - one dramatic number with a short interpretation;
  - a two-column comparison or before/after;
  - a timeline/path for sequences;
  - a full-bleed image or diagram for spatial/visual ideas;
  - a table only when readers need lookup across rows/columns;
  - a quote with attribution when actual words carry the feeling.
- Let a strong element be strong: a big number, a full-width image, or a clean
  table. Do not shrink everything to fit yet another framed card.
- Watch double padding: a rounded box inside another box inside a colour block
  reads as a Russian doll. Use one container level at most.
- Keep **safe margins** from the slide edge. Content flush to the edge is cut on
  some projectors or exports; that is not the moment to test the audience.

## 6. Data, tables, and charts

- The chart title states the takeaway, not only the metric ("Refunds fell by
  half after the new flow"). Source line beneath, small.
- One story per chart. Mute the rest of the series to grey, highlight the
  relevant one with the accent. Label values directly where space allows; drop
  the legend, heavy grid, 3-D effects, and redundant axis ticks.
- Pick the chart from the job: column for compare categories, line for change
  over time, slope or dumbbell for change between two moments, scatter for
  relationship, waterfall for drivers. Bars start at zero; truncated axes need
  a deliberate, honest reason.
- Tables: fewer rows, stronger header, generous row height, right-align
  numbers, left-align text, use tinted row bands or whitespace instead of
  heavy grid lines. If the audience only needs one number out of the table,
  put it on the slide as a takeaway and move the table to appendix.
- Source numbers, dates, units, and definitions exactly. Do not round in a way
  that changes the claim; do not invent missing values or imply causation from
  a correlation.

## 7. Imagery and diagrams

- Prefer real photographs, screenshots, product/work artifacts, maps, and
  diagrams made for this argument over generic stock people, clipart, or random
  abstract gradients.
- Full-bleed images and duotone panels are stronger than a small random picture
  inside a rounded card. Crop with a subject; keep a consistent treatment.
- Every diagram has a reading direction (left→right, top→bottom, loop) and only
  the labels needed. A diagram that needs a paragraph under every box is a
  document, not a slide diagram.
- Icons are punctuation, not evidence. Do not place a rounded-square icon above
  every heading unless the icon carries meaning the words do not.
- Give informative pictures meaningful alt text: what is shown matters, not
  "image.png". Purely decorative pieces can be marked decorative.

## 8. Motion, transitions, and build steps

- For a live deck, motion should reveal structure (build a diagram in order,
  transition from problem to answer) rather than decorate. Default to none if
  the user did not ask.
- A single subtle transition is enough. Avoid simultaneous fly-ins, bouncing,
  typewriter copy, and sound effects. Never hide essential content only in an
  animation that a PDF export loses.

## 9. Copy at slide scale

- Write in the audience's language, not internal jargon. Expand an acronym at
  first use. Cut "赋能、闭环、抓手、alignment, synergy" unless the audience truly
  speaks that way.
- Headline style consistent across slides (sentence or title case). Punctuate
  lists consistently; full sentence bullets get a period, fragments do not.
- Edit hostile copy: placeholder text, lorem ipsum, "点击此处添加标题", double
  spaces, stray punctuation, duplicated labels, "Lorem" images, "TODO".
- Leave facts traceable: source names and dates where the claim appears.

## 10. Deck-level rhythm and the final check

- Vary density and skeleton across sections: a bold quiet statement after a
  data-heavy slide gives the audience air. Section dividers summarise progress
  instead of only saying "Part 2".
- Open with the tension or question that makes the audience lean in; close with
  the decision, ask, or conclusion — not a generic thank-you. A call to an
  internship, a vote, or a next step belongs on the final slide if that is the
  goal.
- **Read the deck at 50% zoom and at full screen**; lines that disappear when
  small are a warning. Then read every slide's headline in order — if they do
  not form a summary, fix the narrative before fixing the fonts.
- **Avoid the AI-deck tells**: a wall of bullets; identical card rows on every
  slide; random icon tiles; untouched Office theme; purple-blue gradient blobs;
  emoji as bullet points; full-paragraph text at 12 pt; stock smiling teams;
  over-stuffed comparison tables; "Thank you" with nothing to ask for; one
  slide where the deck suddenly becomes a different brand.
- The goal is not to look like a template. Make one or two deliberate moves
  that serve this argument (a real photograph, one heroic number, a strong
  type size, a surprising comparison) and let everything else be quiet craft.
