"""Temporal: tense, dates and 'when' — future vs. past, wrong dates."""
from __future__ import annotations

import re
from typing import List

from ..cues import find_cues
from ..lexicons import FUTURE, HEDGE_STRONG, PAST_FORM, PAST_VERB_EXCEPTIONS
from ..models import AlignedPair, Finding, Severity
from ..text import extract_time_exprs, is_future_pointing, mask_month_may, time_compatible
from .base import DocContext

_HEADLINE_TO = re.compile(r"^\W*((?:[\w'’\-\.$%]+\s+){0,4}?[\w'’\-]+)\s+to\s+[a-z]{2,}", re.IGNORECASE)
# A headline subject has no finite verb: "Council to vote" yes, "Company did not respond to" no.
_FINITE = {"did", "does", "do", "is", "are", "was", "were", "has", "have", "had", "not", "will",
           "can", "could", "would", "should", "may", "might", "going", "able", "want", "wants",
           "need", "needs", "used", "how", "way", "time"}


def _headline_future(text: str) -> bool:
    """'Council to vote on budget' is a headline future; 'wants to' / 'did not respond to' are not."""
    m = _HEADLINE_TO.match(text)
    if not m:
        return False
    tokens = [t.lower() for t in m.group(1).split()]
    return not any(t in _FINITE or t.endswith("ed") for t in tokens)


def _has_past_form(text: str) -> bool:
    return any(w.lower() not in PAST_VERB_EXCEPTIONS for w in PAST_FORM.findall(text))


def detect(pair: AlignedPair, ctx: DocContext) -> List[Finding]:
    src, drv = pair.source, pair.derived
    s_time, d_time = extract_time_exprs(src.text), extract_time_exprs(drv.text)
    s_future = find_cues(FUTURE, src)
    d_future = find_cues(FUTURE, drv)
    d_has_future = bool(d_future) or _headline_future(drv.text)
    d_hedged = bool(find_cues(HEDGE_STRONG, drv, mask=mask_month_may))
    out: List[Finding] = []

    if s_time and d_time and not any(
            time_compatible(a.norm, b.norm) for a in s_time for b in d_time):
        same_kind = {t.kind for t in s_time} == {t.kind for t in d_time}
        a, b = s_time[0], d_time[0]
        out.append(Finding(
            "temporal", "time_expression_changed",
            Severity.HIGH if same_kind else Severity.MEDIUM,
            f'The timing changed: source says "{a.text}", derived says "{b.text}".',
            source_span=src.span, derived_span=drv.span, confidence=0.7 if same_kind else 0.45))
    elif s_future and not d_has_future and not d_hedged:
        if not any(is_future_pointing(t.norm) for t in d_time):
            severity = Severity.HIGH if _has_past_form(drv.text) else Severity.MEDIUM
            cue = s_future[0]
            out.append(Finding(
                "temporal", "future_to_assertion", severity,
                f'The source describes something still to come ("{cue.span.text}"); '
                "the derived text presents it as already happening or done.",
                source_span=cue.span, derived_span=drv.span,
                confidence=0.7 if severity == Severity.HIGH else 0.5))
    elif d_has_future and not s_future and not ctx.has_future and _has_past_form(src.text):
        out.append(Finding(
            "temporal", "past_to_future", Severity.MEDIUM,
            "The source reports something that already happened; "
            "the derived text presents it as upcoming.",
            source_span=src.span, derived_span=drv.span, confidence=0.5))
    return out
