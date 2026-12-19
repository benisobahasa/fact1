# Roadmap

The goal is not a clever model; it is an **annotated benchmark and an open evaluation kit** that
newsrooms can trust, plus a checker light enough to adopt.

## Before building more (validation)
1. **Competitor and prior-art sweep** — GitHub, papers, commercial tools; update `prior-art.md`.
2. **Newsroom interviews** — 10+ editors/social editors. Is meaning drift a costly, recurring
   problem? What do they use today? What false-alarm rate would make them switch it off?
3. **Decide the real scope** from 1–2 (the seed taxonomy may change).

## 8-month plan (if funded)
| Month | Work |
|---|---|
| 1 | Interviews, taxonomy revision, annotation guidelines v1 |
| 2 | Collect real source/derived pairs (incl. published corrections); annotation tooling |
| 3 | Double annotation round 1; inter-annotator agreement report |
| 4 | Detectors v2 on dev; NLI and LLM baselines on the benchmark |
| 5 | Version comparison + audit workflow; Google Docs/Slack-friendly integration |
| 6 | Held-out evaluation; error analysis; false-positive reduction |
| 7 | Pilot with partner newsrooms; time-to-review measurement |
| 8 | Documentation, release, write-up |

## Known gaps
* Independent annotation and inter-annotator agreement (seed v0 has neither).
* Multilingual support (taxonomy is language-general; lexicons are English).
* Real-world data (seed v0 is synthetic and author-written).
* Any evidence of adoption.
