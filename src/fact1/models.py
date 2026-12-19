"""Core data structures shared across fact1."""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Any, Dict, Optional


class Severity(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @classmethod
    def parse(cls, value: Any) -> "Severity":
        if isinstance(value, cls):
            return value
        if isinstance(value, int):
            return cls(value)
        try:
            return cls[str(value).strip().upper()]
        except KeyError as exc:  # pragma: no cover - trivial
            raise ValueError(f"Unknown severity: {value!r}") from exc

    @property
    def label(self) -> str:
        return self.name.lower()


# The five categories of the fact1 taxonomy (see docs/taxonomy.md) ...
CORE_CATEGORIES = ("modality", "negation", "temporal", "attribution", "context")
# ... plus experimental extras that are not part of the headline benchmark.
ALL_CATEGORIES = CORE_CATEGORIES + ("numeric",)


@dataclass(frozen=True)
class Span:
    text: str
    start: int
    end: int

    def to_dict(self) -> Dict[str, Any]:
        return {"text": self.text, "start": self.start, "end": self.end}


@dataclass(frozen=True)
class Sentence:
    text: str
    start: int
    end: int

    @property
    def span(self) -> Span:
        return Span(self.text, self.start, self.end)


@dataclass
class AlignedPair:
    """A derived sentence together with the source sentence it was built from."""

    source: Sentence
    derived: Sentence
    score: float


@dataclass
class Finding:
    category: str
    subtype: str
    severity: Severity
    message: str
    source_span: Optional[Span] = None
    derived_span: Optional[Span] = None
    confidence: float = 0.6
    id: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "category": self.category,
            "subtype": self.subtype,
            "severity": self.severity.label,
            "message": self.message,
            "confidence": self.confidence,
            "source_span": self.source_span.to_dict() if self.source_span else None,
            "derived_span": self.derived_span.to_dict() if self.derived_span else None,
        }
