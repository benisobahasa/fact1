# Contributing

The most valuable contribution is **a real example the tool gets wrong** — a missed drift or a false alarm.

1. Open an issue with the "Benchmark example" template, or add a row to `benchmark/data/` following
   `benchmark/README.md`. Use text you are free to share (your own writing or public-domain/CC text).
2. Code changes: `pip install -e .[dev]`, then `pytest` and `ruff check .` must pass.
3. Lexicon changes (`src/fact1/lexicons.py`) need at least one test showing what they fix.
4. **Do not tune on the test split.** Fix bugs against `dev` examples; `test` is reported, not optimised.

By contributing you agree your work is released under the MIT licence.
