"""LLM-as-judge backend (experimental). Bring your own model via a `complete` callable.

    judge = LLMJudge(complete=lambda prompt: my_client.complete(prompt))
    check(source, derived, config=Config(backends=[judge]))

The judge asks for strict JSON, so any provider works. No network calls are made by fact1.
"""
from __future__ import annotations

import json
import re
from typing import Callable, List

from ..models import ALL_CATEGORIES, AlignedPair, Finding, Severity

PROMPT = """You are an editorial integrity checker. Compare a SOURCE sentence from a verified \
news article with a DERIVED sentence (a headline, social post, newsletter line or script).

Report only changes of MEANING in these categories:
- modality: hedges or certainty (may/could/expected/reportedly) added, dropped or changed
- negation: negation or polarity added, dropped or flipped
- temporal: tense, dates or timing changed (future shown as done, wrong date)
- attribution: who said it changed, or a statement became a fact
- context: a condition or qualifier (pending, unless, at least, only for) was dropped

Ignore style, brevity, and facts you cannot check against the SOURCE.

SOURCE: {source}
DERIVED: {derived}

Answer with JSON only, no prose: {{"findings": [{{"category": "...", "severity": \
"low|medium|high", "explanation": "..."}}]}}. Use {{"findings": []}} if meaning is preserved."""


class LLMJudge:
    def __init__(self, complete: Callable[[str], str]):
        self._complete = complete

    def assess(self, pair: AlignedPair, ctx: object) -> List[Finding]:
        raw = self._complete(PROMPT.format(source=pair.source.text, derived=pair.derived.text))
        return self.parse(raw, pair)

    @staticmethod
    def parse(raw: str, pair: AlignedPair) -> List[Finding]:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            return []
        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError:
            return []
        out: List[Finding] = []
        for item in data.get("findings", []):
            category = str(item.get("category", "")).lower()
            if category not in ALL_CATEGORIES:
                continue
            try:
                severity = Severity.parse(item.get("severity", "medium"))
            except ValueError:
                severity = Severity.MEDIUM
            out.append(Finding(category, "llm_judgement", severity,
                               str(item.get("explanation", "")).strip() or "Flagged by LLM judge.",
                               source_span=pair.source.span, derived_span=pair.derived.span,
                               confidence=0.5))
        return out
