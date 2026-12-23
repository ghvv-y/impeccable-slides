# critique — a scored design review

Use when the user asks "how does this deck look?", wants a review, a second
opinion, or where to improve. Critique is a judgement of the deck as
communication, not a lint dump. Run the checker and render the slides first;
quote concrete evidence for every point.

## Method

1. Read the outline and the rendered slides. Write down, in one sentence, what
   this deck is trying to make the audience think/do and whether you believe it.
2. Read the headline sequence alone. Where does it stop making an argument?
3. Look at each slide at presentation size as a first-time audience. Three
   seconds each: what do you see first, second, third? Is that the intended
   order? Where does your eye get stuck?
4. Run `slides.py check --json`. Use findings as evidence; do not enumerate
   every tiny-text line in the prose. If a finding conflicts with the brief or
   is a false positive, say so in one line.
5. Score the six dimensions below. Be hard but fair: a solid professional deck
   is usually 70–85; 90+ is exceptional. Do not score high for polish when the
   story is weak.

## Scorecard (100 points)

| Dimension | What earns the points | Points |
|---|---|---|
| **Message & narrative** | A clear throughline; headlines carry the argument in sequence; opening creates tension; closing resolves with an ask/conclusion; facts are credible and sourced | /25 |
| **Visual hierarchy** | One focal point per slide; unmistakable reading order; intentional title/body/evidence sizes; variation in skeleton by content type | /20 |
| **Typography & legibility** | Type scale works at room distance; Chinese/English pairing; line length and spacing; no clipped text or 9 pt body copy on a projector slide | /20 |
| **Colour & imagery** | Palette has roles and contrast; imagery is specific and well-cropped; diagrams/charts earn their space; nothing is decoration without purpose | /15 |
| **Evidence & data** | Charts chosen for the question; takeaways in titles; clean axes/labels; tables readable or moved to appendix; no misleading scales or invented numbers | /10 |
| **Consistency & craft** | Grid, margins, footers, number formats, components repeat on purpose; every slide finishes; no placeholder copy or broken marks | /10 |

Interpretation: **90–100** exceptional, ship it with pride; **80–89** strong,
small fixes left; **70–79** solid but friction the audience feels; **60–69**
needs structural work; **below 60** rethink before polishing.

## Output format

Keep it compact and specific; write in the user's language.

```
## Critique — <file> (N slides)
Score: 76/100 — solid, friction on 3 slides
One-line verdict: ...

| Dimension | Score | Evidence |
| ... | xx/25 | ... |

### What works (keep)
- ... (cite slide numbers)

### The three fixes that matter most
1. **Slide 9 — clipped content at the right edge.** Four text boxes and a card
   run 2.07 in past the canvas; the fourth year is cut. Fix the grid to four
   columns inside the current margin. (Impact: audience literally misses a year.)
2. ...
3. ...

### Slide notes (only the ones worth a comment)
- Slide 3 — ... ; slide 7 — ...

### Checker summary
P0 x / P1 y / P2 z; notable ids ... . Limitations: overflow estimate only;
render confirmed on slides ... .
```

## Rules of the critique

- Start with the biggest lived problem, not the smallest technical one. A
  typographic nit on a story-less deck is not the top finding.
- Separate **fix now** from **nice to have**. Three high-leverage fixes max in
  the main list; put the rest in a short appendix or omit.
- Name the slide, the exact thing you saw, and the consequence for the
  audience. "Title might be better" is not critique.
- When the deck is good, say what specifically earns it and do not manufacture
  problems. When it is weak, say why without insults.
- Offer to fix the top items: load `distill`, `typeset`, `layout`, `bolder`,
  `quieter`, or proceed directly if the user already asked for changes.
- Do not judge the font or palette against fashion alone. If the brief pins a
  brand, critique what the deck does with it.
