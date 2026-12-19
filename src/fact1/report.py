"""Editorial audit report: what changed, where, and why it was flagged."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .models import CORE_CATEGORIES, Finding, Sentence, Severity

_ASPECT_LABELS = {
    "modality": "Modality (certainty)",
    "negation": "Negation / polarity",
    "temporal": "Temporal",
    "attribution": "Attribution",
    "context": "Context / conditions",
    "numeric": "Numeric (experimental)",
}


@dataclass
class Report:
    report_id: str
    source: str
    derived: str
    fmt: Optional[str] = None
    findings: List[Finding] = field(default_factory=list)
    aligned: int = 0
    unaligned: List[Sentence] = field(default_factory=list)

    # ------------------------------------------------------------------ verdicts
    @property
    def risk(self) -> Optional[Severity]:
        return max((f.severity for f in self.findings), default=None)

    @property
    def meaning_changed(self) -> bool:
        """True when at least one finding is medium severity or higher."""
        return any(f.severity >= Severity.MEDIUM for f in self.findings)

    def by_category(self) -> Dict[str, List[Finding]]:
        out: Dict[str, List[Finding]] = {}
        for f in self.findings:
            out.setdefault(f.category, []).append(f)
        return out

    # ------------------------------------------------------------------- output
    def to_dict(self) -> Dict[str, Any]:
        return {
            "report_id": self.report_id,
            "format": self.fmt,
            "meaning_changed": self.meaning_changed,
            "risk": self.risk.label if self.risk else "none",
            "aligned_sentences": self.aligned,
            "unaligned_derived_sentences": [s.text for s in self.unaligned],
            "findings": [f.to_dict() for f in self.findings],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    def to_text(self) -> str:
        risk = self.risk.label if self.risk else "none"
        verdict = "MEANING CHANGED" if self.meaning_changed else "no significant drift found"
        lines = [f"fact1 report {self.report_id}" + (f" | format: {self.fmt}" if self.fmt else ""),
                 f"Verdict: {verdict} (risk: {risk})", ""]
        for f in self.findings:
            lines.append(f"[{f.severity.label.upper()}] {f.category}/{f.subtype}  ({f.id})")
            if f.source_span:
                lines.append(f'  source : "{_clip(f.source_span.text)}"')
            if f.derived_span:
                lines.append(f'  derived: "{_clip(f.derived_span.text)}"')
            lines.append(f"  why    : {f.message}")
            lines.append("")
        if self.unaligned:
            lines.append("Not checked (no matching source sentence):")
            lines += [f'  - "{_clip(s.text)}"' for s in self.unaligned]
        return "\n".join(lines).rstrip() + "\n"

    def to_markdown(self) -> str:
        risk = self.risk.label if self.risk else "none"
        verdict = "Meaning changed" if self.meaning_changed else "No significant drift found"
        grouped = self.by_category()
        out = ["# fact1 editorial integrity report",
               f"**Report ID:** `{self.report_id}`" + (f" | **Format:** {self.fmt}" if self.fmt else ""),
               f"**Verdict:** {verdict} (risk: {risk})", "",
               "## Summary", "", "| Aspect | Result |", "|---|---|"]
        for cat in CORE_CATEGORIES + (("numeric",) if "numeric" in grouped else ()):
            n = len(grouped.get(cat, []))
            out.append(f"| {_ASPECT_LABELS[cat]} | " + (f"Changed ({n})" if n else "OK") + " |")
        out += ["", "## Findings", ""]
        if not self.findings:
            out.append("_None._")
        for i, f in enumerate(self.findings, 1):
            out.append(f"### {i}. [{f.severity.label.upper()}] {f.category} — {f.subtype}  (`{f.id}`)")
            if f.source_span:
                out.append(f'- **Source:** "{_clip(f.source_span.text)}"')
            if f.derived_span:
                out.append(f'- **Derived:** "{_clip(f.derived_span.text)}"')
            out.append(f"- **Why:** {f.message}")
            out.append("- **Editor decision:** accept / fix / ignore (reason required) — "
                       "record with `fact1 decide`")
            out.append("")
        if self.unaligned:
            out += ["## Not checked", "", "Derived sentences with no matching source sentence:", ""]
            out += [f'- "{_clip(s.text)}"' for s in self.unaligned]
        return "\n".join(out).rstrip() + "\n"


def _clip(text: str, limit: int = 140) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"
