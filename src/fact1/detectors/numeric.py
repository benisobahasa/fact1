"""Numeric (experimental): figures that changed between source and derived text."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

from ..models import AlignedPair, Finding, Severity
from ..text import extract_time_exprs, mask_spans
from .base import DocContext

_NUM = re.compile(
    r"(?<![\w.])[$€£]?(\d[\d,]*(?:\.\d+)?)"
    r"(?:\s?(%|percent|per cent|thousand|million|billion|trillion)|([kKmMbB])\b)?")
_SCALE = {"thousand": 1e3, "k": 1e3, "million": 1e6, "m": 1e6, "billion": 1e9, "b": 1e9,
          "trillion": 1e12}


@dataclass(frozen=True)
class Number:
    value: float
    unit: str
    text: str


def extract_numbers(text: str) -> List[Number]:
    spans = [(t.start, t.end) for t in extract_time_exprs(text)]
    masked = mask_spans(text, spans)
    out: List[Number] = []
    for m in _NUM.finditer(masked):
        value = float(m.group(1).replace(",", ""))
        word = (m.group(2) or m.group(3) or "").lower()
        unit = ""
        if word in ("%", "percent", "per cent"):
            unit = "%"
        elif word in _SCALE:
            value *= _SCALE[word]
        out.append(Number(round(value, 6), unit, text[m.start():m.end()]))
    return out


def detect(pair: AlignedPair, ctx: DocContext) -> List[Finding]:
    drv = pair.derived
    d_nums = extract_numbers(drv.text)
    if not d_nums:
        return []
    out: List[Finding] = []
    for num in d_nums:
        if (num.value, num.unit) in ctx.numbers:
            continue
        if ctx.numbers:
            out.append(Finding(
                "numeric", "numeric_changed", Severity.HIGH,
                f'The figure "{num.text}" does not appear in the source.',
                source_span=pair.source.span, derived_span=drv.span, confidence=0.6))
        else:
            out.append(Finding(
                "numeric", "numeric_added", Severity.MEDIUM,
                f'The derived text introduces a figure ("{num.text}") that the source lacks.',
                source_span=pair.source.span, derived_span=drv.span, confidence=0.5))
    return out
