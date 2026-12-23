# Contributing

Thanks for considering a contribution! This project is an independent,
unofficial slide-deck adaptation of ideas from
[Impeccable](https://github.com/pbakaus/impeccable). Please keep that spirit:
opinionated craft guidance plus calm, evidence-based checks.

## Ways to help

- **Report a false positive or a missed defect** with a small `.pptx` (safe to
  share publicly) or a minimal python-pptx script that reproduces it.
- **Propose a rule** by describing the measurable defect, the evidence a user
  would need to fix it, and which severity it deserves.
- **Improve references** (`references/*.md`) or translations. Playbooks are
  commands for an AI agent; keep them concrete and short.
- **Share examples** of before/after decks (with permission and no private
  information).

## Development

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m py_compile scripts/slides.py
```

- The checker must stay **deterministic**: no LLM calls, no network, no API keys.
- Add a unit test for every new rule or changed threshold. Use synthetic decks
  built with python-pptx, not private user files.
- Each finding needs a stable `rule` id, `severity` in P0–P3, `slide` number
  (0 for deck-level), message with the evidence, `evidence` object, and a
  concrete `suggestion`.
- Heuristics must stay conservative and state their limits in the README,
  `SKILL.md`, and `references/audit.md`. A false alarm erodes trust faster than
  a missed polish nit.
- Keep the README's acknowledgement of Paul Bakaus and Impeccable, and keep
  `LICENSE` and `NOTICE.md` intact.

## Pull requests

Small, focused PRs are easiest to review. Describe the observed problem, what
changed, and the before/after output. If you change UI copy or thresholds,
mention which README/reference lines need updating. By contributing you agree
that your contribution is licensed under Apache-2.0.

Please be kind in issues and reviews. This is a volunteer project and an
unofficial adaptation; maintainers may not respond immediately.
