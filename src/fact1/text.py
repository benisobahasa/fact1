"""Lightweight text utilities: sentence splitting, tokenisation, stemming, time expressions.

These are deliberately dependency-free so fact1 runs anywhere (including a newsroom
laptop). They are heuristic; see docs/design.md for known limitations.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Set, Tuple

from .lexicons import ALIGN_STOP
from .models import Sentence

_ABBREVIATIONS = (
    "Mr.", "Mrs.", "Ms.", "Dr.", "Prof.", "Sen.", "Rep.", "Gov.", "Lt.", "Sgt.", "Capt.",
    "Gen.", "St.", "Jr.", "Sr.", "Inc.", "Corp.", "Co.", "Ltd.", "vs.", "etc.", "No.",
    "U.S.", "U.K.", "U.N.", "D.C.",
)
_SPLIT_RX = re.compile(
    r"(?<=[.!?][\"”’')\]])\s+(?=[\"“‘'(\[]?[A-Z0-9])"
    r"|(?<=[.!?])\s+(?=[\"“‘'(\[]?[A-Z0-9])"
    r"|\n\s*\n"
)


def _protect(text: str) -> str:
    """Hide full stops that do not end sentences (length-preserving)."""
    out = text
    for abbr in _ABBREVIATIONS:
        out = out.replace(abbr, abbr[:-1] + "\x00")
    return re.sub(r"\b([A-Z])\.(?=\s*[A-Z]\b)", "\\1\x00", out)


def split_sentences(text: str) -> List[Sentence]:
    protected = _protect(text)
    sentences: List[Sentence] = []
    pos = 0
    for match in _SPLIT_RX.finditer(protected):
        _append(text, pos, match.start(), sentences)
        pos = match.end()
    _append(text, pos, len(text), sentences)
    return sentences


def _append(text: str, start: int, end: int, out: List[Sentence]) -> None:
    chunk = text[start:end]
    stripped = chunk.strip()
    if not stripped:
        return
    lead = len(chunk) - len(chunk.lstrip())
    first = start + lead
    out.append(Sentence(stripped, first, first + len(stripped)))


_WORD_RX = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?")


def words(text: str) -> List[str]:
    return [w.lower().replace("’", "'") for w in _WORD_RX.findall(text)]


_SUFFIXES = ("ations", "ation", "ments", "ment", "ings", "ing", "als", "al", "ed", "es", "s", "e")


def stem(word: str) -> str:
    """A tiny suffix stripper, good enough to align 'approved'/'approve'/'approval'."""
    w = word.lower().replace("’", "'")
    if w.endswith("'s"):
        w = w[:-2]
    if w.endswith("ies") and len(w) > 4:
        w = w[:-3] + "y"
    for suffix in _SUFFIXES:
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            return w[: -len(suffix)]
    return w


def content_stems(text: str) -> Set[str]:
    return {stem(w) for w in words(text) if w not in ALIGN_STOP and len(w) > 1}


# --------------------------------------------------------------- ambiguous month names
_MONTH_PREPOSITIONS = {
    "in", "on", "of", "since", "until", "till", "by", "during", "last", "next", "this",
    "early", "late", "mid", "from", "through", "before", "after", "every", "each",
}
_AMBIGUOUS_MONTHS = re.compile(r"\b(May|March)\b")


def _is_month(text: str, match: "re.Match[str]") -> bool:
    before = text[: match.start()].rstrip().split()
    prev = before[-1].lower().strip(",.;:()\"'") if before else ""
    nxt = text[match.end():].lstrip()[:1]
    return prev in _MONTH_PREPOSITIONS or nxt.isdigit()


def mask_month_may(text: str) -> str:
    """Blank out 'May' when it is a month so it is not mistaken for the modal verb."""
    chars = list(text)
    for match in re.finditer(r"\bMay\b", text):
        if _is_month(text, match):
            for i in range(match.start(), match.end()):
                chars[i] = " "
    return "".join(chars)


# ------------------------------------------------------------------- time expressions
_WEEKDAYS = "monday|tuesday|wednesday|thursday|friday|saturday|sunday"
_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December")
_REL = re.compile(
    r"\b(?:today|tonight|yesterday|tomorrow)\b"
    r"|\b(?:this|last|next)\s+(?:week|month|year|quarter|season|morning|afternoon|evening|"
    r"weekend|" + _WEEKDAYS + r")\b"
    r"|\bin the coming (?:days|weeks|months|years)\b"
    r"|\bearlier this (?:week|month|year)\b",
    re.IGNORECASE,
)
_ABS = re.compile(
    r"\b(?:" + "|".join(_MONTHS) + r")(?:\s+\d{1,2}(?:st|nd|rd|th)?)?(?:,?\s+(?:19|20)\d{2})?\b"
    r"|\b(?:19|20)\d{2}\b"
    r"|\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)s?\b"
)


@dataclass(frozen=True)
class TimeExpr:
    norm: str
    kind: str  # "rel" or "abs"
    start: int
    end: int
    text: str


def _normalise_time(raw: str) -> str:
    out = re.sub(r"(\d)(?:st|nd|rd|th)\b", r"\1", raw.lower()).replace(",", " ")
    out = re.sub(r"\s+", " ", out).strip()
    return out[:-1] if re.fullmatch(r"(?:" + _WEEKDAYS + r")s", out) else out


def extract_time_exprs(text: str) -> List[TimeExpr]:
    found: List[TimeExpr] = []
    for kind, rx in (("rel", _REL), ("abs", _ABS)):
        for m in rx.finditer(text):
            if re.fullmatch(r"May|March", m.group(0)) and not _is_month(text, m):
                continue
            found.append(TimeExpr(_normalise_time(m.group(0)), kind, m.start(), m.end(), m.group(0)))
    # keep the longest of any overlapping matches
    found.sort(key=lambda t: (t.start, -(t.end - t.start)))
    kept: List[TimeExpr] = []
    for item in found:
        if kept and item.start < kept[-1].end:
            continue
        kept.append(item)
    return kept


def time_compatible(a: str, b: str) -> bool:
    return (a == b or a.endswith(" " + b) or b.endswith(" " + a)
            or a.startswith(b + " ") or b.startswith(a + " "))


def is_future_pointing(norm: str) -> bool:
    return norm.startswith("next ") or norm in ("tomorrow",) or "coming" in norm


def mask_spans(text: str, spans: List[Tuple[int, int]]) -> str:
    chars = list(text)
    for start, end in spans:
        for i in range(start, end):
            chars[i] = " "
    return "".join(chars)
