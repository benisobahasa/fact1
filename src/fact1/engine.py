"""The fact1 engine: align a derived text to its source, run detectors, build a report."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple

from .align import align
from .detectors import DETECTORS, DocContext
from .models import ALL_CATEGORIES, AlignedPair, Finding, Severity
from .report import Report
from .text import split_sentences


@dataclass
class Config:
    """Runtime options.

    min_severity   findings below this level are dropped from the report
    align_threshold  minimum share of a derived sentence's content found in a source sentence
    categories     which taxonomy categories to run
    backends       optional extra assessors (NLI model, LLM judge); see fact1.backends
    """

    min_severity: Severity = Severity.LOW
    align_threshold: float = 0.5
    categories: Tuple[str, ...] = ALL_CATEGORIES
    backends: Sequence[object] = field(default_factory=tuple)


def _finding_id(f: Finding) -> str:
    raw = "|".join([
        f.category, f.subtype,
        f.source_span.text if f.source_span else "",
        f.derived_span.text if f.derived_span else "",
    ])
    return f"{f.category[:3]}-{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:6]}"


def check(source: str, derived: str, *, fmt: Optional[str] = None,
          config: Optional[Config] = None) -> Report:
    """Compare a derived text (headline, social post, newsletter blurb, script...) to its source."""
    cfg = config or Config()
    pairs, unaligned = align(split_sentences(source), split_sentences(derived),
                             cfg.align_threshold)
    ctx = DocContext.build(source)
    findings: List[Finding] = []
    for pair in pairs:
        findings.extend(_run_pair(pair, ctx, cfg))

    seen = set()
    unique: List[Finding] = []
    for f in findings:
        if f.severity < cfg.min_severity:
            continue
        f.id = _finding_id(f)
        if f.id in seen:
            continue
        seen.add(f.id)
        unique.append(f)
    unique.sort(key=lambda f: (-int(f.severity),
                               f.derived_span.start if f.derived_span else 0, f.category))

    report_id = hashlib.sha1((source + "\x00" + derived).encode("utf-8")).hexdigest()[:12]
    return Report(report_id=report_id, source=source, derived=derived, fmt=fmt,
                  findings=unique, aligned=len(pairs), unaligned=unaligned)


def _run_pair(pair: AlignedPair, ctx: DocContext, cfg: Config) -> List[Finding]:
    out: List[Finding] = []
    for name in cfg.categories:
        detector = DETECTORS.get(name)
        if detector:
            out.extend(detector(pair, ctx))
    for backend in cfg.backends:
        out.extend(backend.assess(pair, ctx))  # type: ignore[attr-defined]
    return out
