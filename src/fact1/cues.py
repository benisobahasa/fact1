"""Cue matching helpers shared by the detectors."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, List, Optional, Pattern

from .models import Sentence, Span


@dataclass(frozen=True)
class Cue:
    label: str
    span: Span


def find_cues(rx: Pattern[str], sentence: Sentence,
              mask: Optional[Callable[[str], str]] = None) -> List[Cue]:
    text = sentence.text
    haystack = mask(text) if mask else text
    cues: List[Cue] = []
    for m in rx.finditer(haystack):
        raw = text[m.start():m.end()]
        label = re.sub(r"\s+", " ", raw.lower())
        cues.append(Cue(label, Span(raw, sentence.start + m.start(), sentence.start + m.end())))
    return cues


def whole(text: str) -> Sentence:
    """Treat a full document as one big 'sentence' (used for document-level checks)."""
    return Sentence(text, 0, len(text))
