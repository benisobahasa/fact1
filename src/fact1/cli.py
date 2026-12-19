"""Command line interface: fact1 check | diff | decide | bench."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from .audit import DECISIONS, AuditLog
from .engine import Config, check
from .models import Severity
from .versions import compare_versions


def _read(path: str) -> str:
    return sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="fact1", description="Catch meaning drift in repurposed news content.")
    from . import __version__
    p.add_argument("--version", action="version", version=f"fact1 {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="compare a derived text to its source article")
    c.add_argument("--source", required=True, help="path to the verified article ('-' for stdin)")
    grp = c.add_mutually_exclusive_group(required=True)
    grp.add_argument("--derived", help="path to the derived text")
    grp.add_argument("--derived-text", help="derived text given inline (e.g. a headline)")
    c.add_argument("--format", dest="fmt", help="label: headline, social, newsletter, video_script")
    c.add_argument("--output", choices=["text", "json", "markdown"], default="text")
    c.add_argument("--min-severity", default="low", choices=["low", "medium", "high"])
    c.add_argument("--fail-on", choices=["low", "medium", "high"],
                   help="exit with status 1 if any finding is at least this severe (for CI/CMS hooks)")

    d = sub.add_parser("diff", help="compare two versions of the same article")
    d.add_argument("old")
    d.add_argument("new")
    d.add_argument("--min-severity", default="low", choices=["low", "medium", "high"])

    e = sub.add_parser("decide", help="record an editor decision on a finding")
    e.add_argument("--log", default="fact1-audit.jsonl")
    e.add_argument("--report-id", required=True)
    e.add_argument("--finding", required=True)
    e.add_argument("--decision", required=True, choices=DECISIONS)
    e.add_argument("--reason", required=True)
    e.add_argument("--editor")
    e.add_argument("--new-text")

    b = sub.add_parser("bench", help="evaluate systems on the benchmark")
    b.add_argument("--data", help="path to a benchmark JSONL file (default: bundled seed set)")
    b.add_argument("--split", default="dev", choices=["dev", "test", "all"])
    b.add_argument("--json", action="store_true", help="print machine-readable results")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = _build_parser().parse_args(argv)

    if args.cmd == "check":
        derived = args.derived_text if args.derived_text is not None else _read(args.derived)
        cfg = Config(min_severity=Severity.parse(args.min_severity))
        report = check(_read(args.source), derived, fmt=args.fmt, config=cfg)
        print({"text": report.to_text, "json": report.to_json,
               "markdown": report.to_markdown}[args.output]())
        if args.fail_on and report.risk and report.risk >= Severity.parse(args.fail_on):
            return 1
        return 0

    if args.cmd == "diff":
        cfg = Config(min_severity=Severity.parse(args.min_severity))
        diff = compare_versions(_read(args.old), _read(args.new), cfg)
        for item in diff.flagged:
            print(f'- "{item.old.text}"\n+ "{item.new.text}"')
            for f in item.report.findings:
                print(f"    [{f.severity.label.upper()}] {f.category}/{f.subtype}: {f.message}")
            print()
        for s in diff.removed:
            print(f'removed: "{s.text}"')
        for s in diff.added:
            print(f'added:   "{s.text}"')
        return 0

    if args.cmd == "decide":
        entry = AuditLog(args.log).record(args.report_id, args.finding, args.decision,
                                          args.reason, args.editor, args.new_text)
        print(f'recorded {entry["decision"]} for {entry["finding_id"]} at {entry["timestamp"]}')
        return 0

    if args.cmd == "bench":
        from .bench.evaluate import format_results, load_dataset, run_benchmark
        examples = load_dataset(args.data)
        results = run_benchmark(examples, split=args.split)
        if args.json:
            import json
            print(json.dumps(results, indent=2))
        else:
            print(format_results(results))
        return 0
    return 2  # pragma: no cover


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
