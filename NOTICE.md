# Notices

## Impeccable (inspiration and structure)

**Original work:** Impeccable — https://github.com/pbakaus/impeccable  
**Author:** Paul Bakaus and contributors  
**Original licence:** Apache License 2.0  
**Original website:** https://impeccable.style

`impeccable-slides` is an independent, unofficial adaptation of Impeccable's
approach for slide decks. It is not affiliated with or endorsed by Impeccable or
its author. The full Apache License 2.0 text is in `LICENSE`.

### What was taken / changed

- **Borrowed ideas and vocabulary:** the command-oriented design vocabulary
  (`shape`, `polish`, `bolder`, `quieter`, `typeset`, `distill`, `critique`,
  `audit`, `document`, `colorize`, `adapt`), the "the brief wins" and
  "refinement preserves; redesign replaces" principles, the scored critique and
  severity ordering (P0–P3), and the general `SKILL.md` + `references/` package
  layout.
- **Newly written for slides:** all prose in `SKILL.md`, `references/*.md`, and
  the README. The material was re-authored for PowerPoint layout, typography,
  narrative, and projection constraints; no web/CSS reference file was copied.
- **New implementation:** `scripts/slides.py` and `tests/test_slides.py` are an
  original Python checker for OOXML/PowerPoint based on `python-pptx`. No
  upstream Rust engine, JavaScript hook, live mode, browser extension, or UI
  was copied or included.

No upstream file other than the licence text (required by Apache-2.0) is
redistributed verbatim.

## Runtime dependencies (not bundled)

- **python-pptx** — MIT License — https://github.com/scanny/python-pptx
- **Pillow** — HPND License — https://python-pillow.org
