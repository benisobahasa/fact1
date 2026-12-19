# fact1

**Preserve the meaning. Protect the reporting.**

fact1 is an open-source editorial integrity checker. It compares a **verified article** with the
things a newsroom makes from it — headlines, social posts, newsletter blurbs, video scripts — and
flags where the *meaning* drifted: a hedge disappeared, a condition was dropped, a claim lost its
speaker, "next month" became "now".

It is **not** a fact-checker (it never asks whether the article is true), **not** a transcription
tool, and **not** a writing assistant. It checks one thing: *did repurposing change what the
verified reporting actually said?*

```text
Source    Officials said the proposal may be approved next month, pending environmental review.
Headline  Officials approve controversial proposal.

[HIGH]   modality/hedge_dropped     "may"  -> stated as fact
[MEDIUM] context/condition_dropped  "pending environmental review" omitted
[MEDIUM] temporal/future_to_assertion  "next month" -> presented as done
[LOW]    attribution/attribution_dropped  a statement became an action
```

Editors can **accept**, **fix** or **ignore** each warning, and every decision needs a recorded
reason (`fact1 decide`), producing an audit trail.

## Status: alpha — read this first

* The detectors are **transparent, rule-based heuristics** (no model download, no network, runs
  offline). They are fast and explainable, and they have real limits: English only, sentence-level,
  and tuned on a small seed set. See [docs/design.md](docs/design.md#known-limitations).
* The seed benchmark (71 examples) was **written by the maintainers, together with the rules**.
  It has **not** been independently annotated. Treat the numbers below as a smoke test, not as
  evidence of real-world accuracy. Building a properly annotated benchmark is the main goal of
  the project — see [docs/roadmap.md](docs/roadmap.md).
* No newsroom has validated this yet. If you work in a newsroom, we would like to hear whether
  the problem is worth solving for you (open an issue).

## Install

```bash
git clone https://github.com/<you>/fact1 && cd fact1
pip install -e ".[dev]"          # core has zero runtime dependencies
pytest -q
```

## Use

```bash
# one derived text against its article
fact1 check --source examples/article.txt --derived examples/derived_headline.txt --format headline
fact1 check --source examples/article.txt --derived-text "Officials approve proposal." --output markdown

# fail a CI job / CMS hook when something medium-or-worse slips through
fact1 check --source a.txt --derived post.txt --fail-on medium

# what changed in meaning between two drafts of an article
fact1 diff draft1.txt draft2.txt

# record an editor decision (reason required)
fact1 decide --report-id 07dddc5d7bf1 --finding mod-da6cc4 --decision fix --reason "Restored the hedge"
```

```python
from fact1 import check
report = check(article_text, headline_text, fmt="headline")
report.meaning_changed      # True / False
for f in report.findings:   # category, subtype, severity, message, source_span, derived_span
    print(f.severity.label, f.category, f.message)
```

## What it detects

| Category | Example of drift |
|---|---|
| **Modality** | "may be approved" → "approved" (also: hedge added, certainty added) |
| **Negation / polarity** | "did not endorse" → "endorses"; "rejected" → "approves"; "fell" → "rose" |
| **Temporal** | "will announce" → "announced"; "last year" → "next year"; "2027" → "2026" |
| **Attribution** | "the mayor claimed X" → "X"; wrong speaker; "said" → "admitted" |
| **Context** | "pending review", "up to", "except…", "at least", "unless…" dropped |
| *Numeric (experimental)* | "4%" → "14%" |

Definitions, severity rubric and edge cases: [docs/taxonomy.md](docs/taxonomy.md).

## Benchmark (seed v0)

`benchmark/data/seed_v0.jsonl` — 71 examples (46 drift, 25 faithful controls) across headline,
social, newsletter and video-script formats, split into `dev` (used while developing the rules) and
`test` (run once at the end). Systems: the fact1 rules, and a lexical-overlap baseline standing in
for "semantic similarity" (its threshold is fitted on dev only).

| Split | System | Precision | Recall | F1 | False-positive rate |
|---|---|---|---|---|---|
| dev (n=38) | fact1 rules | 1.000 | 0.960 | 0.980 | 0.000 |
| dev | lexical overlap | 0.778 | 0.280 | 0.412 | 0.154 |
| **test (n=33)** | **fact1 rules** | **0.913** | **1.000** | **0.955** | **0.167** |
| test | lexical overlap | 0.833 | 0.238 | 0.370 | 0.083 |

How to read this: the dev numbers are inflated because the rules were built against those
examples. The test split is the more honest number, but the same people wrote both splits, so it
is still optimistic. What the table *does* show reliably is that **similarity-style checks miss
most meaning drift**: "approved" vs "may be approved" looks nearly identical lexically. Per-category
results and the three test-set mistakes are in [docs/benchmark.md](docs/benchmark.md). Not yet run:
NLI-model and LLM baselines (the hooks exist in `fact1.backends`).

Reproduce: `fact1 bench --split dev`, `fact1 bench --split test`.

## How it works

1. Split source and derived text into sentences; align each derived sentence to the source sentence
   that contains most of its content.
2. Run one detector per taxonomy category over each aligned pair (cue lexicons + simple structure).
3. Produce a report: category, severity, the source span, the derived span, and a plain-language
   reason. Sentences with no source match are listed as *not checked* rather than guessed at.

Optional backends (`fact1.backends`): an NLI model and a bring-your-own-LLM judge. Both are
experimental and exist mainly so newsrooms can benchmark *their own* AI tools with the same
framework.

## Roadmap, prior art, contributing

* [docs/roadmap.md](docs/roadmap.md) — what is missing and in what order
* [docs/prior-art.md](docs/prior-art.md) — related research and how fact1 differs
* [CONTRIBUTING.md](CONTRIBUTING.md) — the most useful contribution is an example fact1 gets wrong

MIT licensed.
