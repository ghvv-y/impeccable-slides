# shape — narrative and storyboard before pixels

Use for a new deck or when an existing deck has no clear argument. Output a
storyboard the user can react to before (or while) building slides.

## 1. Brief in five answers

Infer from the user's material first; ask only what cannot be inferred.

1. **Audience** — who sits in the room, what they already know, what they fear
   or doubt, what they must decide.
2. **Occasion and setting** — pitch, review, defense, class, roadshow, conference
   keynote; live stage, projector, or read-as-PDF; how long the talk really is.
3. **Desired change** — from (current belief/action) → to (belief/action after).
   A deck that only "introduces" something has not decided its job.
4. **Throughline** — one sentence the audience should repeat tomorrow.
5. **Constraints** — time, slide cap, brand/template, required facts, aspect
   ratio, language, anything sensitive.

Write `DECK.md` (see `init.md`) when these deserve to persist.

## 2. Story beats (pick a shape that fits)

- **Pitch**: tension → who hurts → insight → product/what you built → proof →
  business/evidence → ask. Show the change, not a feature list.
- **Review / 汇报**: result → why it happened → what we learned → what is next
  → decision/ask. Lead with the answer; the audience is not there for suspense.
- **Academic / competition defense**: question → method/approach → evidence →
  interpretation → contribution → limitations. One slide per argument.
- **Teaching**: prior knowledge → tension/example → concept → worked example →
  practice/pitfall → takeaway. Change pace every few minutes.
- **Personal growth / career narrative**: who I am → goal/why → gap/evidence →
  what I did → what changed → plan/commitment. Keep it concrete, not a slogan.
- **Short talk**: fewer beats, not shorter bullets. A 4-minute talk is usually
  6–10 slides with one idea each.

## 3. Storyboard table

Make a small table before building. Every row earns its existence.

| # | Job (what changes in their head) | Headline (full claim) | Evidence / visual | Format |
|---|---|---|---|---|
| 1 | Hook: why this matters | "Carbon accounting is now a job skill, not a slogan" | One startling fact with source | Big statement |
| 2 | Understand the gap | "We can teach ..." | 2-column gap map | Diagram |

Rules for the table:

- **Headline column reads as a summary** on its own. Label-only titles
  ("Background", "Method") are not done yet.
- **Evidence / visual**: name the specific artifact — a number, chart, photo,
  screenshot, quote, diagram. "Bullet points" is not a visual.
- **Format varies** with the job. Do not assign "3 cards" to every row.
- If a row cannot be stated in one claim, split it. If a row's evidence does
  not exist, mark `[data needed]`; never make it up.
- Apply the density budgets in `principles.md`; note what moves to appendix or
  speaker notes.
- Mark slides that are spoken only vs. read later. A handout may carry more,
  but the live path still has to be clear.

## 4. Sequence tests

- Read only the headlines top to bottom. Does it make an argument, not a list?
- For each headline ask "so what?" — the answer should be the next beat or the
  visible evidence.
- Check the time. Each beat needs a spoken duration; trim beats, not meaning.
- The last beat is an ask, a decision, or a conclusion; the first earns
  attention with tension, not with an agenda slide.
- The deck should work without the speaker for reading order, but need the
  speaker for nuance.

## 5. Hand-off

Write the storyboard into `DECK.md` (or a `storyboard.md` under
`.impeccable-slides/`). Build to it, then render the result. If the user
provided a finished `.pptx`, use the same table to diagnose first: list the
existing headlines inline, mark which rows are missing or double-stuffed, then
load the relevant commands (`distill`, `typeset`, `bolder`, `layout`…).

Do not start by applying decoration; a weak storyline cannot be rescued by
fonts. Do not return only a storyboard when the user asked for a finished deck:
use it as the plan and continue to build unless the brief explicitly stops at
planning.
