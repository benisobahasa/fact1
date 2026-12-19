"""Context: conditions and qualifiers that limit a claim ('pending review', 'at least')."""
from __future__ import annotations

import re
from typing import List

from ..cues import Cue, find_cues
from ..lexicons import PHRASE_CUE_WORDS, QUALIFIER_STRONG, QUALIFIER_WEAK
from ..models import AlignedPair, Finding, Severity, Span
from ..text import content_stems
from .base import DocContext

_PHRASE_END = re.compile(r"[,.;:—–)]")


def _clause_after(text: str, cue: Cue, offset: int) -> str:
    """The condition clause that follows a cue such as 'pending' or 'unless'."""
    rest = text[cue.span.end - offset:]
    m = _PHRASE_END.search(rest)
    clause = rest[: m.start()] if m else rest
    return " ".join(clause.split()[:8]).strip()


def _retained(cue: Cue, clause: str, d_text: str, d_labels: set, strong: bool) -> bool:
    d_stems = content_stems(d_text)
    wanted = content_stems(clause) if clause else content_stems(cue.label)
    if wanted:
        overlap = len(wanted & d_stems) / len(wanted)
        if overlap >= 0.5:
            return True
    return (not strong and cue.label in d_labels) or (not clause and cue.label in d_labels)


def detect(pair: AlignedPair, ctx: DocContext) -> List[Finding]:
    src, drv = pair.source, pair.derived
    d_strong = {c.label for c in find_cues(QUALIFIER_STRONG, drv)}
    d_weak = {c.label for c in find_cues(QUALIFIER_WEAK, drv)}
    out: List[Finding] = []
    strong_spans: List[Span] = []

    for cue in find_cues(QUALIFIER_STRONG, src):
        clause = _clause_after(src.text, cue, src.start) \
            if cue.label.split()[0] in PHRASE_CUE_WORDS else ""
        if _retained(cue, clause, drv.text, d_strong, strong=True):
            continue
        strong_spans.append(cue.span)
        shown = f"{cue.span.text} {clause}".strip() if clause and not clause.startswith(
            cue.span.text) else cue.span.text
        out.append(Finding(
            "context", "condition_dropped", Severity.MEDIUM,
            f'The source limits the claim ("{shown}"); without it the claim reads as unconditional.',
            source_span=cue.span, derived_span=drv.span, confidence=0.65))

    for cue in find_cues(QUALIFIER_WEAK, src):
        clause = _clause_after(src.text, cue, src.start) \
            if cue.label.split()[0] in PHRASE_CUE_WORDS else ""
        end = cue.span.end + len(clause) + 1
        if any(cue.span.start <= s.start and s.end <= end for s in strong_spans):
            continue  # already reported by the stronger cue inside this clause
        if _retained(cue, clause, drv.text, d_weak, strong=False):
            continue
        shown = f"{cue.span.text} {clause}".strip()
        out.append(Finding(
            "context", "qualifier_dropped", Severity.LOW,
            f'The source qualifies the claim ("{shown}"); the derived text drops that nuance.',
            source_span=cue.span, derived_span=drv.span, confidence=0.4))
    return out
