"""Negation and polarity: 'did not approve' vs 'approved', 'rose' vs 'fell'."""
from __future__ import annotations

from typing import List

from ..cues import find_cues
from ..lexicons import NEGATION, POLARITY_PAIRS
from ..models import AlignedPair, Finding, Severity
from ..text import words
from .base import DocContext


def detect(pair: AlignedPair, ctx: DocContext) -> List[Finding]:
    src, drv = pair.source, pair.derived
    s_neg, d_neg = find_cues(NEGATION, src), find_cues(NEGATION, drv)
    out: List[Finding] = []

    if s_neg and not d_neg:
        cue = s_neg[0]
        out.append(Finding(
            "negation", "negation_dropped", Severity.HIGH,
            f'The source negates ("{cue.span.text}") but the derived text asserts the positive.',
            source_span=cue.span, derived_span=drv.span, confidence=0.7))
    elif d_neg and not s_neg and not ctx.has_negation:
        cue = d_neg[0]
        out.append(Finding(
            "negation", "negation_added", Severity.HIGH,
            f'The derived text negates ("{cue.span.text}") something the source states positively.',
            source_span=src.span, derived_span=cue.span, confidence=0.6))

    s_words, d_words = set(words(src.text)), set(words(drv.text))
    for side_a, side_b in POLARITY_PAIRS:
        for first, second in ((side_a, side_b), (side_b, side_a)):
            if (s_words & first) and not (s_words & second) \
                    and (d_words & second) and not (d_words & first):
                before = sorted(s_words & first)[0]
                after = sorted(d_words & second)[0]
                out.append(Finding(
                    "negation", "polarity_flip", Severity.HIGH,
                    f'The meaning is reversed: source says "{before}", derived says "{after}".',
                    source_span=src.span, derived_span=drv.span, confidence=0.7))
                return out
    return out
