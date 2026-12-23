---
name: impeccable-slides
description: "Use when the user wants to design, build, critique, audit, polish, simplify, or otherwise improve a PowerPoint presentation or .pptx slide deck: pitch decks, business reviews, academic or contest defenses, 汇报, 答辩, 路演, training decks, lecture slides. Provides slide-design direction and a deterministic PPTX checker for typography, clipping, contrast, density, and consistency. Not for editing Word/Excel files or non-slide documents."
version: 0.1.0
license: Apache-2.0
user-invocable: true
---

# Impeccable Slides

Design direction and a deterministic checker for AI agents building slide decks.
Work as a presentation design director: the deck is performed for an audience,
not a document pasted onto rectangles. The bar is a deck that earns attention
and respect in the room, not a deck that merely has every fact on a slide.

## Core principles

- **The brief wins.** Honor the user's pinned brand, template, typeface, event,
  duration, and slide count. Redirecting a clear brief toward your taste is a
  failure. When a style is not pinned, choose one from the audience, occasion,
  and idea — not from a default theme.
- **A slide is a performance, not a page.** One slide = one claim the audience
  should remember. The headline says the claim as a full sentence when possible;
  the body provides only the evidence that claim needs.
- **Readable at the back of the room.** Default 16:9 deck on a 13.333 × 7.5 in
  canvas: titles 32–46 pt, body 18–24 pt, captions and sources no smaller than
  9–10 pt. The checker's floors are deliberately generous: 14 pt comfortable
  body, 11 pt hard floor. Treat every finding as a question about the room.
- **Hierarchy is a choice.** One focal point per slide. Size, weight, colour,
  and position should make the reading order obvious in three seconds.
- **Whitespace is composed, not left over.** Align to a repeatable grid and
  margins; do not stretch a box, shrink type, or add an ornament just to fill
  emptiness. Prefer cutting content over tightening spacing.
- **Evidence over decoration.** Numbers, real images, diagrams, and quotes carry
  slides. Use a chart when shape matters and a table when lookup matters. Every
  claim needs a source; never invent data, quotes, logos, or credentials.
- **Consistency reads as craft.** One display face and one text face, one
  spacing scale, one accent role, and one footer system across the deck. Repeat
  components on purpose. Vary the slide skeleton to fit the content — not every
  slide needs three cards or a two-column split.
- **Refinement preserves; redesign replaces.** Refinement keeps the incumbent
  identity, factual copy, and everything outside scope. A redesign keeps content
  truth and constraints but treats the old look as anti-reference. Do not
  split the difference into a decorative polish on a discarded look.
- **Finish and verify.** A deck is done when the file opens, the changed slides
  render at presentation size without clipped or overlapping text, the numbers
  and sources are actually present, and the checker is re-run. Never claim
  visual success from code or from installation alone.

## Setup

Find the skill's base directory (the loader reports it as the skill resource
base). The checker is `<skill-base>/scripts/slides.py`.

1. **Get a Python with `python-pptx` and Pillow.** In DeepSeek Harness call
   `load_workspace_dependencies` and use the returned `python` path. Elsewhere:
   `python -m pip install python-pptx Pillow`. The system `python` on Windows
   may lack `python-pptx`; do not assume it is the bundled runtime.
2. **Understand the deck in front of the checker.**
   `"<python>" "<skill-base>/scripts/slides.py" outline <deck.pptx> --json`
   gives slide titles, text frames, and notes; read the key slides directly with
   `python-pptx` when details matter.
3. **Run the deterministic pass.**
   `"<python>" "<skill-base>/scripts/slides.py" check <deck.pptx> --json`
   Exit code 0 = clean, 2 = findings, 1 = error. Use `--only` / `--exclude`
   and `--min-severity` when focusing on one concern. `rules` lists ids.
4. **Render before judging.** Use the `document_render` tool (load the `office`
   skill first). If it is unavailable, convert locally with LibreOffice or open
   the deck in PowerPoint. Render the exact slides you will edit at presentation
   size and inspect the images. The checker cannot see font metrics, text
   collisions inside a box, or whether the design has a point of view.

Read `DECK.md` and `DESIGN.md` from the project root if they exist; they are the
authority for audience and visual system. Run `init` / `document` when they do
not exist and the work warrants it. For a one-line question, answer directly.

## Commands

Commands are intents, not a separate executable. If the request names one — or
plainly matches one — read its playbook before acting.

| Command | Playbook | Use for |
|---|---|---|
| `shape` | [Narrative and storyboard](references/shape.md) | Plan a new deck or restructure an existing one before touching slides |
| `init` | [DECK.md](references/init.md) | Capture audience, occasion, goal, and constraints once per project |
| `document` | [DESIGN.md](references/document.md) | Record the existing visual system before changing it |
| `critique` | [Scored critique](references/critique.md) | A design review: strengths, score, three fixes ranked by impact |
| `audit` | [Technical audit](references/audit.md) | Run the checker, verify with renders, report P0–P3 findings |
| `polish` | [Final polish](references/polish.md) | The last quality pass before delivery |
| `typeset` | [Typography](references/typeset.md) | Fix font roles, sizes, hierarchy, Chinese/Latin details |
| `distill` | [Distill](references/distill.md) | Cut copy, split crowded slides, move detail to notes |
| `layout` | [Layout](references/layout.md) | Fix grid, margins, spacing, alignment, and balance |
| `bolder` | [Bolder](references/bolder.md) | Make safe, flat slides more visually committed |
| `quieter` | [Quieter](references/quieter.md) | Remove noise, decoration, and competing accents |
| `colorize` | [Colour](references/colorize.md) | Build a deliberate palette and accessible text contrast |
| `adapt` | [Adapt](references/adapt.md) | Change aspect ratio, venue, or handout/print variation |

With no command: answer the actual request. For an existing deck that needs a
look, default to `critique` + the checker. For a new deck, start with `shape`.
For "just build it", pick the right commands yourself and say what you did.

## The deterministic checker

`slides.py check` reads the `.pptx` XML and reports **measurable evidence**, never
taste. Rules: `off-canvas`, `text-overflow-risk`, `tiny-text`, `wall-of-text`,
`low-contrast`, `font-sprawl`, `image-alt-missing`, `image-low-resolution`,
`placeholder-text`, `empty-slide`. Severity is actionable priority:

- **P0** — broken on screen: content is clipped by the slide edge.
- **P1** — will hurt comprehension or accessibility; fix before ship.
- **P2** — craft, consistency, or comfort issue; fix when it matters.
- **P3** — optional.

Use the JSON when fixing: each finding carries `slide`, `shape`, `message`,
`evidence`, and `suggestion`. Aggregate findings (tiny text, wall of text,
placeholder copy) list every violating shape in `evidence`.

What the checker does **not** know:

- Text overflow is a geometric estimate using font sizes and character widths.
  It runs only when a fixed text box has `auto_size` off; auto-fit frames are
  skipped. A rendered slide decides whether text really clips.
- Contrast is measured only against a solid fill or plain slide background.
  Gradients, pictures, textures, and semi-transparent overlays are skipped.
- Tiny-text thresholds are generous for dense academic or printed takeaway
  decks: comfortable body 14 pt, hard 11 pt; fine print 9 pt / 7.5 pt. A live
  presentation usually deserves 18–24 pt body copy; use judgement by venue.
- Fonts are reported as written on runs; theme-inherited fonts may be absent.
  Charts, SmartArt, animations, transitions, videos, and notes quality are not
  audited. Reading order, pronunciation, and factual truth are yours to check.

When a finding is wrong for the brief, say why in one sentence instead of
silently ignoring it. Never suppress a real P0 to make the report look clean.

## Working loop for edits

1. **Check first, without editing** — run `check --json`; save the baseline if
   comparing before/after.
2. **Look at the actual slides** — render every slide you will touch. Note what
   the checker cannot: focal point, reading order, tone, evidence, legibility.
3. **Load the right playbook(s)** and make one coherent change at a time. Use
   `python-pptx` in the bundled Python; remember CJK fonts also need the
   `a:ea` typeface, not only `run.font.name`. Changing copy often changes fit:
   adjust the layout, not just the text.
4. **Write a new file** — `name-v2.pptx` or `name-polished.pptx` — unless the
   user asked to edit in place. Preserve the original.
5. **Render the changed slides again** and inspect at full size. Fix clipped
   lines, orphaned words, accidental overlaps, and inconsistent spacing.
6. **Re-run `check`** and compare. Report what changed and what remains; state
   any unverified item honestly.

Keep run artifacts under `.impeccable-slides/` in the project, or in a temp
directory; do not leave stray images beside the user's deliverable.

## Boundaries

- Do not add claims, statistics, names, or citations to make a slide look
  stronger. Flag unknowns as `[confirm]` rather than inventing them.
- Do not replace a user's template or brand colours unless the brief explicitly
  asks for a redesign. In that case, say what will change first.
- Do not use animations or transitions as a substitute for structure; skip
  motion unless the user asks or the occasion calls for it.
- Text in images is not editable; when the content is likely to change,
  rebuild it as text boxes or native shapes.
- Respect font licences. Prefer fonts already installed for the audience.
- This skill is an independent adaptation of the ideas and some structure of
  [Impeccable](https://github.com/pbakaus/impeccable) by Paul Bakaus, used under
  the Apache License 2.0. It is not affiliated with or endorsed by Impeccable.
  See `LICENSE` and `NOTICE.md` in this package.
