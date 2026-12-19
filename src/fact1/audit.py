"""Editor decisions on findings, stored as an append-only JSONL audit trail."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .report import Report

DECISIONS = ("accept", "fix", "ignore")


class AuditLog:
    """Append-only log. 'accept' = warning is valid and acknowledged, 'fix' = the derived
    text was corrected (optionally record the new text), 'ignore' = dismissed.
    A reason is mandatory for every decision so the trail stays reviewable."""

    def __init__(self, path: str):
        self.path = Path(path)

    def record(self, report_id: str, finding_id: str, decision: str, reason: str,
               editor: Optional[str] = None, new_text: Optional[str] = None) -> Dict[str, Any]:
        if decision not in DECISIONS:
            raise ValueError(f"decision must be one of {DECISIONS}")
        if not reason or not reason.strip():
            raise ValueError("a reason is required for every editor decision")
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "report_id": report_id,
            "finding_id": finding_id,
            "decision": decision,
            "reason": reason.strip(),
            "editor": editor,
            "new_text": new_text,
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def entries(self, report_id: Optional[str] = None) -> List[Dict[str, Any]]:
        if not self.path.exists():
            return []
        rows = [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines()
                if line.strip()]
        return [r for r in rows if report_id is None or r["report_id"] == report_id]

    def pending(self, report: Report) -> List[str]:
        """Finding ids in `report` that have no recorded decision yet."""
        decided = {r["finding_id"] for r in self.entries(report.report_id)}
        return [f.id for f in report.findings if f.id not in decided]
