# Benchmark

**Seed v0** — `benchmark/data/seed_v0.jsonl`, 71 examples: 46 drift (modality 9, negation 9,
temporal 8, attribution 9, context 9, multi-category 2) and 25 faithful controls; four formats.
Status of every row: `seed-unreviewed` (written by the maintainers, not yet double-annotated).

Metrics: per-category precision/recall/F1 (multi-label gold); binary "meaning changed" precision,
recall, F1 and false-positive rate on faithful controls. A system predicts "meaning changed" when
it emits any medium-or-higher finding; per-category metrics count findings of any severity.

## Results (rules; see `benchmark/results/seed_v0_rules.json`)

| Category | dev P / R / F1 (n) | test P / R / F1 (n) |
|---|---|---|
| modality | 1.00 / 1.00 / 1.00 (7) | 1.00 / 1.00 / 1.00 (5) |
| negation | 1.00 / 1.00 / 1.00 (5) | 1.00 / 1.00 / 1.00 (4) |
| temporal | 1.00 / 1.00 / 1.00 (6) | 0.71 / 1.00 / 0.83 (5) |
| attribution | 0.88 / 1.00 / 0.93 (7) | 0.83 / 1.00 / 0.91 (5) |
| context | 1.00 / 1.00 / 1.00 (6) | 1.00 / 1.00 / 1.00 (5) |

Tiny supports make every number noisy (one example moves a score by 15–20 points).

## Test-split mistakes (left unfixed on purpose)
* `t-006` "Officials will announce the winner on Monday" → "Officials announced the winner."
  Correct temporal finding, plus a spurious attribution finding because *announced* is on the
  speech-verb list.
* `f-014` multi-sentence newsletter blurb: a future cue in the derived text ("will close") is
  flagged as a tense change although it is faithful.
* `f-018` "urged residents to wash…" → "urge residents to wash…": the headline-future heuristic
  misreads "urge … to".
These are exactly the false alarms a real annotated benchmark should surface in bulk.

## Baselines
* `lexical_overlap` — flags drift when too little of the derived content words occur in the source.
  Included to show that similarity-style checks barely see these changes.
* **Not yet run:** NLI model (`fact1.backends.NLIBackend`) and an LLM judge
  (`fact1.backends.LLMJudge`). The hooks are tested with stubs only. Running them against the
  benchmark is the next evaluation step.

## Schema
See `benchmark/README.md`.
