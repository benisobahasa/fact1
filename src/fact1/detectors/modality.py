"""Modality: hedges, certainty, and how sure the source was."""
from __future__ import annotations

from typing import List

from ..cues import find_cues
from ..lexicons import BOOSTERS, HEDGE_STRONG, HEDGE_WEAK
from ..models import AlignedPair, Finding, Severity
from ..text import mask_month_may
from .base import DocContext


def detect(pair: AlignedPair, ctx: DocContext) -> List[Finding]:
    src, drv = pair.source, pair.derived
    s_hedge = find_cues(HEDGE_STRONG, src, mask=mask_month_may)
    d_hedge = find_cues(HEDGE_STRONG, drv, mask=mask_month_may)
    s_weak, d_weak = find_cues(HEDGE_WEAK, src), find_cues(HEDGE_WEAK, drv)
    s_boost, d_boost = find_cues(BOOSTERS, src), find_cues(BOOSTERS, drv)
    out: List[Finding] = []

    if s_hedge and not d_hedge:
        cue = s_hedge[0]
        out.append(Finding(
            "modality", "hedge_dropped", Severity.HIGH,
            f'The source hedges this ("{cue.span.text}") but the derived text states it as fact.',
            source_span=cue.span, derived_span=drv.span, confidence=0.75))
    elif s_weak and not (d_weak or d_hedge):
        cue = s_weak[0]
        out.append(Finding(
            "modality", "weak_hedge_dropped", Severity.LOW,
            f'The source uses "{cue.span.text}" (reported/conditional mood); the derived text drops it.',
            source_span=cue.span, derived_span=drv.span, confidence=0.4))

    if d_hedge and not s_hedge and not ctx.has_hedge:
        cue = d_hedge[0]
        out.append(Finding(
            "modality", "hedge_added", Severity.MEDIUM,
            f'The derived text hedges ("{cue.span.text}") something the source states without doubt.',
            source_span=src.span, derived_span=cue.span, confidence=0.6))

    if d_boost and not s_boost and not s_hedge:
        cue = d_boost[0]
        out.append(Finding(
            "modality", "certainty_added", Severity.MEDIUM,
            f'The derived text adds certainty ("{cue.span.text}") that the source does not express.',
            source_span=src.span, derived_span=cue.span, confidence=0.5))
    return out
