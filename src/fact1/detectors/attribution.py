"""Attribution: who actually said it, and how strongly."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional

from ..lexicons import (
    CONTESTED_VERBS,
    GENERIC_SPEAKERS,
    LOADED_VERBS,
    PRONOUNS,
    SPEECH_RX,
    UNAMBIGUOUS_SPEECH,
)
from ..models import AlignedPair, Finding, Severity, Span
from ..text import content_stems, stem
from .base import DocContext

_CAP = r"[A-Z][\w'’\-\.]*"
_CAP_RUN = re.compile(r"(%s(?:\s+(?:of|de|van|von|the)\s+%s|\s+%s)*)$" % (_CAP, _CAP, _CAP))
_ARTICLE_RUN = re.compile(
    r"\b(?:the|a|an)\s+((?:[A-Za-z][\w'’\-]*\s+){0,2}[A-Za-z][\w'’\-]*)$", re.IGNORECASE)
_FORWARD_CAP = re.compile(r"^\s*(?:the\s+)?(%s(?:\s+%s)*)" % (_CAP, _CAP))
_ACCORDING = re.compile(
    r"\baccording to\s+(?:the\s+)?([A-Za-z][\w'’\-\.]*(?:\s+[A-Z][\w'’\-\.]*)*)", re.IGNORECASE)
_COLON = re.compile(r"^\s*(%s(?:\s+%s){0,3}):\s" % (_CAP, _CAP))


@dataclass(frozen=True)
class Attribution:
    key: Optional[str]      # stemmed last token of the speaker; None for pronouns
    speaker: str
    verb: str
    kind: str               # "verb" | "according" | "colon"
    span: Span
    contested: bool = False
    loaded: bool = False


def _key(raw: str) -> str:
    tokens = re.findall(r"[A-Za-z][\w'’\-]*", raw)
    return stem(tokens[-1]) if tokens else ""


def _speaker_before(before: str) -> Optional[str]:
    before = before.rstrip(" ,")
    last = re.findall(r"[A-Za-z][\w'’\-\.]*", before)[-1:]
    if last and last[0].lower() in PRONOUNS:
        return "<pronoun>"
    m = _CAP_RUN.search(before)
    if m:
        return m.group(1)
    m = _ARTICLE_RUN.search(before)
    if m:
        return m.group(1)
    if last and last[0].lower().strip(".") in GENERIC_SPEAKERS:
        return last[0]
    return None


def extract_attributions(text: str) -> List[Attribution]:
    found: List[Attribution] = []
    for m in SPEECH_RX.finditer(text):
        verb = m.group(0).lower()
        speaker = _speaker_before(text[: m.start()])
        if speaker is None and verb in ("said", "says"):
            fwd = _FORWARD_CAP.match(text[m.end():])
            speaker = fwd.group(1) if fwd else None
        if speaker is None and verb not in UNAMBIGUOUS_SPEECH:
            continue
        key = None if speaker in (None, "<pronoun>") else _key(speaker)
        found.append(Attribution(
            key, speaker or "", verb, "verb", Span(m.group(0), m.start(), m.end()),
            contested=verb in CONTESTED_VERBS, loaded=verb in LOADED_VERBS))
    for m in _ACCORDING.finditer(text):
        found.append(Attribution(
            _key(m.group(1)), m.group(1), "according to", "according",
            Span(m.group(0), m.start(), m.end())))
    m = _COLON.match(text)
    if m:
        found.append(Attribution(
            _key(m.group(1)), m.group(1), ":", "colon", Span(m.group(0), m.start(), m.end())))
    return found


def detect(pair: AlignedPair, ctx: DocContext) -> List[Finding]:
    src, drv = pair.source, pair.derived
    s_attr = extract_attributions(src.text)
    d_attr = extract_attributions(drv.text)
    out: List[Finding] = []

    if s_attr and not d_attr:
        d_stems = content_stems(drv.text)
        contested = any(a.contested for a in s_attr)
        retained = any(a.key and a.key in d_stems for a in s_attr)
        first = s_attr[0]
        severity = Severity.HIGH if contested else (Severity.LOW if retained else Severity.MEDIUM)
        who = first.speaker or "a source"
        out.append(Finding(
            "attribution", "attribution_dropped", severity,
            f'The source attributes this to "{who}" ({first.verb}); the derived text '
            + ("keeps the speaker as the actor but drops the fact that it was a statement."
               if retained and not contested else "presents it without attribution."),
            source_span=Span(first.span.text, src.start + first.span.start,
                             src.start + first.span.end),
            derived_span=drv.span, confidence=0.65))
    elif s_attr and d_attr:
        s_keys = {a.key for a in s_attr if a.key}
        d_keys = {a.key for a in d_attr if a.key}
        if s_keys and d_keys and not (s_keys & d_keys):
            out.append(Finding(
                "attribution", "attribution_swapped", Severity.HIGH,
                "The statement is attributed to a different speaker than in the source.",
                source_span=src.span, derived_span=drv.span, confidence=0.7))
        elif (any(not a.loaded for a in s_attr) and not any(a.loaded for a in s_attr)
              and any(a.loaded for a in d_attr)):
            verb = next(a.verb for a in d_attr if a.loaded)
            out.append(Finding(
                "attribution", "verb_shifted", Severity.MEDIUM,
                f'The speech verb became more loaded ("{verb}"); the source used a neutral one.',
                source_span=src.span, derived_span=drv.span, confidence=0.6))
    elif d_attr and not s_attr and not ctx.has_verb_attribution:
        real = [a for a in d_attr if a.kind in ("verb", "according")]
        if real and not ({a.key for a in real if a.key} & ctx.attribution_keys):
            out.append(Finding(
                "attribution", "attribution_added", Severity.MEDIUM,
                "The derived text attributes a statement to someone the source does not "
                "quote on this point.",
                source_span=src.span, derived_span=drv.span, confidence=0.45))
    return out
