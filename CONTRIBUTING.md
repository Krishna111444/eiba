# Contributing to CleanSight

Thank you for considering a contribution. CleanSight is an independent
research project; contributions of any size are welcome, from typo fixes
to new measurement instruments.

## Ways to contribute

- **Report a problem or ask a question:** open a GitHub issue at
  https://github.com/Krishna111444/eiba/issues. For scientific concerns
  (a claim that seems too strong, a metric that seems off), please say so
  plainly — scientific-integrity issues are treated as the highest
  priority, not as criticism.
- **Improve translations:** the Hindi/Telugu/Tamil strings in
  `cleansight/i18n/translations.py` (mirrored in `web/js/i18n.js`) are
  machine-assisted and not yet native-reviewed. Review by a native
  speaker is one of the most valuable contributions possible.
- **Contribute field data:** see `FIELD_VALIDATION_PROTOCOL.md` for how
  to collect and annotate validation photos (privacy rules included).
- **Code:** fork, branch, and open a pull request.

## Ground rules for code changes

1. **Honesty invariants are non-negotiable.** No change may fabricate a
   value, present simulated data as real, score "disease risk", or remove
   a stated limitation/disclaimer. See `METHODOLOGY_AND_ETHICS.md` — it is
   the project's contract with its users.
2. **Tests:** run `python -m pytest` before opening a PR; new behaviour
   needs a test. The suite must pass.
3. **Privacy:** nothing may store photos, unrounded coordinates, or
   personal identifiers. The storage layer's rounding and opt-in rules
   (`cleansight/storage/scans.py`) apply to all new features.
4. **Licensing:** code contributions are accepted under the MIT licence;
   data under CC BY 4.0. Only merge third-party data/models whose licence
   permits it, and record the provenance.

## Development setup

See the README's "Setup from scratch" section. Python 3.11+, PyTorch
(CUDA optional — CPU works for everything except training), then
`pip install -r requirements.txt` and `python -m pytest` to verify.
