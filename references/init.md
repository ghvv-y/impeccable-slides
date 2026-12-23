# init — write DECK.md

Run once per deck or project when the audience and occasion need to persist.
Read what exists first and ask only what you cannot infer. Do not invent.

## Inputs to look for

- The user's brief, messages, and attached research/notes
- An existing `.pptx` (read it with `slides.py outline` and `python-pptx`)
- A brand or template guide, required facts/numbers, the event or course rules
- Existing `DECK.md` / `DESIGN.md`; update rather than duplicate

## Write `DECK.md` in the project root

Use this template (keep sections that are known, leave gaps marked `[confirm]`):

```markdown
# DECK.md — <deck name>

## Audience
- Who is in the room / on the call:
- What they already know:
- What they doubt, fear, or care about:
- How they will view this (live projector, laptop, printed, read later):

## Occasion
- Event, date, setting:
- Duration / slide budget:
- Language and tone:
- Required constraints (brand, template, school, legal, data):

## Desired change
- Before I speak they think / do:
- After they should think / do:
- One sentence they repeat tomorrow:
- The ask or decision:

## Evidence and sources
- Must-use facts/data with source and date:
- Assets available (photos, screenshots, diagrams, logo):
- Unknowns to confirm (never invented):

## Story beats
| # | Job | Headline (full claim) | Evidence / visual | Format |
|---|---|---|---|---|

## Notes
- Open questions:
- Last updated:
```

Guidance:

- Write the throughline as a sentence, not a category. "Recruiters rejected our
  CVs for missing hands-on carbon accounting evidence" beats "career planning".
- If the deck is competitive/defensive (contest, interview, thesis defense),
  record judging criteria and personal truth that may be checked.
- If the audience has mixed roles, name the primary decision-maker and what the
  others need.
- If the occasion requires a fixed template or brand file, name the exact file
  and note which choices are locked in `DESIGN.md`.

## After writing

Show the user a compact summary of the brief and what you assumed. For a new
deck continue to `shape`; for an existing deck continue to `document` or
`critique`. Do not ask the user every question at once; ask only questions
whose answers would change the deck's direction. When the user skips a question,
proceed with a reasonable assumption and mark it `[assumed]` in DECK.md.
