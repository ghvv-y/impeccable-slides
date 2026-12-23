# polish — the last quality pass

Use just before delivery, after the argument and layout are already sound.
Polish preserves identity and content; it does not redesign or inflate scope.

## Order of operations (cheap, high impact first)

1. **Re-read the storyline.** Headlines only. Fix any claim that is vague,
   duplicated, or ungrammatical before touching visuals.
2. **Fix broken geometry.** Re-run `slides.py check --json`. Resolve all P0s
   (off-canvas, clipped content). Then P1s: estimated overflow, low contrast,
   serious tiny type. Recheck after each batch.
3. **Normalise the system.** Put titles on one left axis, body on one grid;
   equalise margins, gap sizes, card padding, and footer placement; make font
   sizes come from the scale in `DESIGN.md`; unify number precision, units,
   punctuation, case, and source-line format.
4. **Typography details.** Remove orphan/widow lines, a dangling single glyph,
   or a last word that jumps to its own line. Balance multi-line titles
   deliberately. Fix Chinese/Latin spacing (use taste: no space needed between
   CJK and punctuation, do not put spaces inside numbers). Avoid commas at the
   start of a line; use the language's quotation marks consistently. Make sure
   emphasis is not applied to whole paragraphs.
5. **Finish each slide.** Check that every element has a reason: stray rules,
   misaligned bullets, empty placeholder shapes, duplicate captions, leftover
   "click to add" shapes, or a decorative icon that does not help. Remove or
   align it. Look at the corners and the bottom edge at full size.
6. **Last-slide and first-slide check.** The title slide tells the audience
   what this is and why to care. The closing slide carries the claim or ask,
   not only "谢谢聆听". Both carry the same brand system as the inside pages.
7. **Render every slide again**, at presentation size. Look at each for
   clipped lines, overlapping text, tinted-on-tinted contrast, and visual
   imbalance. Fix, then re-run `slides.py check`. A clean report is necessary
   but not sufficient: style is still your judgement.
8. **Save and deliver.** Write to a new file (e.g. `name-polished.pptx`) unless
   asked to overwrite. Confirm the file opens with `python-pptx`; if possible
   open the export in PowerPoint/LibreOffice. Mention anything not verified.

## Polish does not mean

- changing the deck's concept or replacing the user's brand;
- adding decorative gradients, glows, or animations for their own sake;
- shrinking type to make text fit;
- rewriting factual copy without checking meaning (never silently change facts
  or data);
- "fixing" intentional exceptions recorded in DESIGN.md;
- claiming success from the checker alone without rendering.

## A fast quality loop in the shell

```
# baseline before editing
python scripts/slides.py check deck.pptx --json > before.json

# after edits — focus on what's still there
python scripts/slides.py check deck-polished.pptx --json > after.json

# compare counts and confirm P0 is gone
python -c "import json; b=json.load(open('before.json'))['summary']; a=json.load(open('after.json'))['summary']; print('before',b); print('after',a)"
```

Then tick off: rendered changed slides, visually inspected original and output,
delivered file path stated, remaining limitations stated.
