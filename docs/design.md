# Design

```
source ─┐                                   ┌─ modality   ─┐
        ├─ split → align ─ aligned pairs ───┼─ negation   ─┤→ findings → Report (text/json/md)
derived ┘   (containment on stemmed words)  ├─ temporal   ─┤        ↓
                                            ├─ attribution┤   AuditLog (editor decisions)
                                            ├─ context    ─┤
                                            └─ numeric    ─┘   + optional backends (NLI, LLM judge)
```

* `text.py` – sentence splitter, tokenizer, light stemmer, time-expression extractor.
* `align.py` – each derived sentence → best source sentence by containment of content stems.
* `detectors/*.py` – one module per category; each exposes `detect(pair, ctx) -> [Finding]`.
* `DocContext` – whole-source facts, so "something was *added*" rules do not misfire when a
  derived sentence merges several source sentences.
* `engine.check` – orchestration, de-duplication, stable finding ids.
* `versions.py` – sentence diff between two drafts, with drift checks on changed sentences.
* `audit.py` – append-only JSONL of editor decisions; a reason is mandatory.
* `backends/` – NLI model and bring-your-own-LLM assessors, plugged in via `Config.backends`.
* `bench/` – loader, metrics and baselines.

**Why rules first.** Meaning drift in these categories is tied to a small set of linguistic cues, so
rules are explainable to editors ("you dropped *may*") and need no model. They are also the
baseline any learned system has to beat on the benchmark.

## Known limitations
* English only; lexicons are hand-written and incomplete.
* Sentence-level: a hedge in a *different* source sentence than the aligned one is not seen.
* Alignment is lexical; heavy paraphrase may leave a sentence "not checked".
* Headline conventions produce false alarms, e.g. "Officials urge residents to wash hands" can be
  read as a future ("urge … to wash"), and a derived verb such as "announced" is treated as a
  speech verb even when it describes an action (both seen in the seed test split).
* Past-tense detection is a suffix/irregular-verb heuristic.
* Numbers written as words ("two") are not compared.
* Evaluated only on a small, self-authored seed set (see README).
