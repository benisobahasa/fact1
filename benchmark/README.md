# Benchmark data

`data/seed_v0.jsonl` — one JSON object per line:

| field | meaning |
|---|---|
| `id` | stable id (`m-` modality, `n-` negation, `t-` temporal, `a-` attribution, `c-` context, `x-` multi, `f-` faithful) |
| `split` | `dev` (use freely while developing) or `test` (report only; do not tune on it) |
| `format` | `headline`, `social`, `newsletter`, `video_script` |
| `source` | verified source passage |
| `derived` | repurposed text |
| `label` | `drift` or `faithful` |
| `categories` | list from `modality, negation, temporal, attribution, context` (empty if faithful) |
| `severity` | `none`, `low`, `medium`, `high` |
| `rationale` | one-sentence justification |
| `status` | `seed-unreviewed` → `single-annotated` → `double-annotated` → `adjudicated` |

Seed rows are original sentences written by the maintainers; none are copied from published articles.
Add examples via an issue or pull request (see `CONTRIBUTING.md` and `docs/annotation-guidelines.md`).
