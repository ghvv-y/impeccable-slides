# distill — cut, split, simplify

Use when slides feel crowded, read like documents, or the audience has to work
to find the point. This is the highest-leverage design command.

## Diagnose the crowding

Ask of each slide: **what is the one sentence the audience must remember?**
If you cannot say it, the slide is not defined yet. Then find what supports it
and what is merely present. Common signs: >6 bullets, paragraphs, every slide
is a three-column card grid, 12 pt body copy, whole sentences in tables, a busy
chart with three messages.

Run `slides.py check --json` and look at `wall-of-text` plus `evidence` for
content char/paragraph counts. The checker counts; you decide what to keep.

## Moves, in order

1. **Write the takeaway as the headline** (a claim with a verb). If the
   existing title is a label ("现状", "方案"), turn it into the point.
2. **Keep one idea.** If a slide has two claims or two "but/however"s, split it
   unless they are direct proof/counterpoint in a comparison layout.
3. **Cut whole bullets** that repeat the headline or the previous slide. Keep
   the most surprising evidence. Details the speaker can say aloud belong in
   speaker notes.
4. **Replace sentences with evidence.** A paragraph about growth → one big
   number with a short reading line and source. A list of features → a before /
   after or a real screenshot. A process in prose → a simple labelled diagram.
5. **Tighten what remains.** One claim per bullet; front-load the important
   words; cut qualifiers, throat-clearing, duplicated units. Do not change
   facts, numbers, names, or commitments while tightening.
6. **Move the lookup material** — full data tables, methodology, references,
   dense appendix — to backup slides after the closing slide, labelled
   "Appendix". The main deck should stand alone for the core argument.
7. **Use the layout for air.** More space between blocks, fewer rules and
   boxes; remove frames around content that does not need one. Whitespace is a
   design element, not wasted space.
8. **Re-render, re-check.** Ensure type did not grow beyond the boxes and no
   content vanished. Compare before/after slide count, word counts, and the
   checker's `wall-of-text` list.

## What not to cut

- Sources, definitions, or units needed to read a number honestly.
- Legal, safety, or compliance disclaimers the user requires.
- Required content from a template, rubric, or evaluation criteria.
- The user's deliberate editorial choices (a quote, a manifesto list) when they
  serve the moment; density rules do not override meaning.

## Useful patterns after the cut

- **Assertion slide**: bold headline + 2–4 short support lines, no boxes.
- **Hero number**: one number large, one sentence of interpretation, source at
  9–10 pt. Put the comparison in a small secondary line, not a table.
- **Comparison**: two columns with equal weight; add the decision line.
- **Timeline**: 3–5 dated milestones, labels above, short proof below.
- **Quote**: actual quote set large, attribution and source. Do not invent or
  smooth a quote.
- **Question/pause slide**: a single sentence with a lot of air before a turn.

Finish the deck and tell the user what moved to notes/appendix. Do not simply
delete needed evidence without giving it a home.
