"""Shared plumbing for detectors."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, List, Set

from ..cues import find_cues, whole
from ..lexicons import FUTURE, HEDGE_STRONG, NEGATION
from ..models import AlignedPair, Finding
from ..text import mask_month_may


@dataclass
class DocContext:
    """Document-level facts about the *source*, used by 'something was added' checks.

    A derived sentence may legitimately merge information from several source
    sentences, so rules that say "the derived text introduced X" consult the whole
    source rather than only the aligned sentence.
    """

    source_text: str
    has_hedge: bool = False
    has_negation: bool = False
    has_future: bool = False
    attribution_keys: Set[str] = field(default_factory=set)
    has_verb_attribution: bool = False
    numbers: Set[tuple] = field(default_factory=set)

    @classmethod
    def build(cls, source_text: str) -> "DocContext":
        from .attribution import extract_attributions
        from .numeric import extract_numbers

        doc = whole(source_text)
        ctx = cls(source_text=source_text)
        ctx.has_hedge = bool(find_cues(HEDGE_STRONG, doc, mask=mask_month_may))
        ctx.has_negation = bool(find_cues(NEGATION, doc))
        ctx.has_future = bool(find_cues(FUTURE, doc))
        attrs = extract_attributions(source_text)
        ctx.attribution_keys = {a.key for a in attrs if a.key}
        ctx.has_verb_attribution = any(a.kind in ("verb", "according") for a in attrs)
        ctx.numbers = {(n.value, n.unit) for n in extract_numbers(source_text)}
        return ctx


Detector = Callable[[AlignedPair, DocContext], List[Finding]]
