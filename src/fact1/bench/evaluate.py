"""Benchmark harness: per-category precision/recall plus binary drift detection.

Systems
  rules    the fact1 rule-based engine
  lexical  a lexical-overlap baseline (stand-in for 'semantic similarity'): flags drift when
           too little of the derived text's content appears in the source; its threshold is
           fitted on the dev split only
NLI and LLM baselines plug in through fact1.backends (not run here, see docs/benchmark.md).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..engine import Config, check
from ..models import CORE_CATEGORIES, Severity
from ..text import content_stems, split_sentences

DEFAULT_DATA = Path(__file__).resolve().parents[3] / "benchmark" / "data" / "seed_v0.jsonl"
REQUIRED = {"id", "split", "format", "source", "derived", "label", "categories"}


def load_dataset(path: Optional[str] = None) -> List[Dict[str, Any]]:
    p = Path(path) if path else DEFAULT_DATA
    if not p.exists():
        raise FileNotFoundError(f"benchmark file not found: {p} (pass --data)")
    rows = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    for row in rows:
        missing = REQUIRED - set(row)
        if missing:
            raise ValueError(f"{row.get('id')}: missing fields {sorted(missing)}")
    return rows


def _containment(source: str, derived: str) -> float:
    d = content_stems(derived)
    s = set().union(*[content_stems(x.text) for x in split_sentences(source)]) if source else set()
    return len(d & s) / len(d) if d else 1.0


def predict_rules(ex: Dict[str, Any]) -> Dict[str, Any]:
    report = check(ex["source"], ex["derived"], fmt=ex["format"],
                   config=Config(min_severity=Severity.LOW))
    return {"categories": {f.category for f in report.findings if f.category in CORE_CATEGORIES},
            "drift": report.meaning_changed}


def fit_lexical_threshold(dev: List[Dict[str, Any]]) -> float:
    best_t, best_f1 = 0.5, -1.0
    for t in [x / 20 for x in range(4, 20)]:
        preds = [_containment(e["source"], e["derived"]) < t for e in dev]
        f1 = _prf([p for p in preds], [e["label"] == "drift" for e in dev])[2]
        if f1 > best_f1:
            best_t, best_f1 = t, f1
    return best_t


def _prf(pred: List[bool], gold: List[bool]):
    tp = sum(p and g for p, g in zip(pred, gold))
    fp = sum(p and not g for p, g in zip(pred, gold))
    fn = sum(g and not p for p, g in zip(pred, gold))
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return round(prec, 3), round(rec, 3), round(f1, 3)


def run_benchmark(examples: List[Dict[str, Any]], split: str = "dev") -> Dict[str, Any]:
    dev = [e for e in examples if e["split"] == "dev"]
    chosen = examples if split == "all" else [e for e in examples if e["split"] == split]
    gold_drift = [e["label"] == "drift" for e in chosen]
    faithful = [e for e in chosen if e["label"] == "faithful"]

    rule_preds = [predict_rules(e) for e in chosen]
    tau = fit_lexical_threshold(dev)
    lex_drift = [_containment(e["source"], e["derived"]) < tau for e in chosen]
    rule_drift = [p["drift"] for p in rule_preds]

    def fpr(pred: List[bool]) -> float:
        flagged = sum(p for p, e in zip(pred, chosen) if e["label"] == "faithful")
        return round(flagged / len(faithful), 3) if faithful else 0.0

    per_cat: Dict[str, Dict[str, Any]] = {}
    for cat in CORE_CATEGORIES:
        gold = [cat in e["categories"] for e in chosen]
        pred = [cat in p["categories"] for p in rule_preds]
        prec, rec, f1 = _prf(pred, gold)
        per_cat[cat] = {"precision": prec, "recall": rec, "f1": f1, "support": sum(gold)}

    def binary(pred: List[bool]) -> Dict[str, Any]:
        prec, rec, f1 = _prf(pred, gold_drift)
        return {"precision": prec, "recall": rec, "f1": f1, "false_positive_rate": fpr(pred)}

    return {
        "split": split, "n_examples": len(chosen), "n_drift": sum(gold_drift),
        "n_faithful": len(faithful),
        "lexical_threshold": tau,
        "binary_drift": {"rules": binary(rule_drift), "lexical_overlap": binary(lex_drift)},
        "per_category_rules": per_cat,
        "note": "Seed set authored by the repository maintainers; not yet independently annotated.",
    }


def format_results(r: Dict[str, Any]) -> str:
    lines = [f"split={r['split']}  n={r['n_examples']} (drift={r['n_drift']}, faithful={r['n_faithful']})",
             "", "Binary drift detection (meaning changed vs preserved)",
             f"{'system':<18}{'P':>7}{'R':>7}{'F1':>7}{'FPR':>7}"]
    for name, m in r["binary_drift"].items():
        lines.append(f"{name:<18}{m['precision']:>7}{m['recall']:>7}{m['f1']:>7}{m['false_positive_rate']:>7}")
    lines += ["", "Per-category (rules, any severity)",
              f"{'category':<14}{'P':>7}{'R':>7}{'F1':>7}{'support':>9}"]
    for cat, m in r["per_category_rules"].items():
        lines.append(f"{cat:<14}{m['precision']:>7}{m['recall']:>7}{m['f1']:>7}{m['support']:>9}")
    lines += ["", r["note"]]
    return "\n".join(lines)
