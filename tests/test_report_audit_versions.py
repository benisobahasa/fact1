import json

import pytest

from fact1 import check, compare_versions
from fact1.audit import AuditLog

SRC = "Officials said the proposal may be approved next month, pending environmental review."
DRV = "Officials approve controversial proposal."


def test_report_serialisation():
    report = check(SRC, DRV, fmt="headline")
    data = json.loads(report.to_json())
    assert data["meaning_changed"] is True and data["risk"] == "high"
    assert {f["category"] for f in data["findings"]} >= {"modality", "temporal", "context"}
    md = report.to_markdown()
    assert "| Modality (certainty) | Changed" in md and "fact1 editorial integrity report" in md
    assert "MEANING CHANGED" in report.to_text()


def test_finding_ids_are_stable():
    assert [f.id for f in check(SRC, DRV).findings] == [f.id for f in check(SRC, DRV).findings]


def test_audit_log_requires_reason_and_tracks_pending(tmp_path):
    report = check(SRC, DRV)
    log = AuditLog(str(tmp_path / "audit.jsonl"))
    assert log.pending(report) == [f.id for f in report.findings]
    with pytest.raises(ValueError):
        log.record(report.report_id, report.findings[0].id, "ignore", "  ")
    with pytest.raises(ValueError):
        log.record(report.report_id, report.findings[0].id, "maybe", "because")
    log.record(report.report_id, report.findings[0].id, "fix", "Restored the hedge.", editor="ed")
    assert report.findings[0].id not in log.pending(report)
    assert log.entries(report.report_id)[0]["editor"] == "ed"


def test_compare_versions_flags_meaning_change():
    old = "The vote may happen next week. The mayor did not comment."
    new = "The vote happens next week. The mayor did not comment."
    diff = compare_versions(old, new)
    assert len(diff.flagged) == 1
    assert diff.flagged[0].new.text == "The vote happens next week."
    assert any(f.category == "modality" for f in diff.flagged[0].report.findings)


def test_compare_versions_reports_added_and_removed():
    diff = compare_versions("One fact. Two facts.", "One fact. A brand new paragraph here.")
    assert [s.text for s in diff.removed] == ["Two facts."]
    assert [s.text for s in diff.added] == ["A brand new paragraph here."]
