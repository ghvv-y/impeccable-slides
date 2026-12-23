# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/).

## [0.1.0] — 2026-12-23

First public release.

### Added

- DSH skill `impeccable-slides` with 13 deck-design command playbooks:
  `shape`, `init`, `document`, `critique`, `audit`, `polish`, `typeset`,
  `distill`, `layout`, `bolder`, `quieter`, `colorize`, `adapt`.
- `references/principles.md` — the shared slide-craft floor: narrative,
  density budgets, typography, colour roles, grid, data, imagery, anti-slop.
- Deterministic Python checker `scripts/slides.py` using python-pptx:
  - `off-canvas`, `text-overflow-risk`, `tiny-text`, `wall-of-text`,
    `low-contrast`, `font-sprawl`, `image-alt-missing`,
    `image-low-resolution`, `placeholder-text`, `empty-slide`
  - `outline` and `rules` subcommands, JSON output, `--only` / `--exclude` /
    `--min-severity`, exit codes 0/2/1
- 17 regression tests built on synthetic decks.
- Apache-2.0 licence, `NOTICE.md` with upstream attribution and changes, and a
  README that thanks Paul Bakaus and the Impeccable project up front.

### Notes

- Independent, unofficial adaptation inspired by
  [Impeccable](https://github.com/pbakaus/impeccable). Not affiliated with or
  endorsed by Paul Bakaus.
- No upstream Rust engine, hook, live mode, browser extension, or UI included.
