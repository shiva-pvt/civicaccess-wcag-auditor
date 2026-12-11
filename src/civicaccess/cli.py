"""CLI entry point for CivicAccess WCAG 2.2 Auditor."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from civicaccess.auditor import audit_html
from civicaccess.reporters import to_html_report, to_sarif, to_table_report


def collect_html_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    return sorted(p for p in target.rglob("*.html") if p.is_file())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit HTML files for WCAG 2.2 AA compliance.")
    parser.add_argument("--path", required=True, help="HTML file or directory to audit")
    parser.add_argument("--format", choices=["json", "sarif", "html", "table"], default="json")
    parser.add_argument("--fail-on", choices=["none", "error", "warning"], default="error")
    args = parser.parse_args(argv)

    files = collect_html_files(Path(args.path))
    if not files:
        print(f"No HTML files found under {args.path}", file=sys.stderr)
        return 2

    reports = [audit_html(f.read_text(encoding="utf-8"), source=str(f)) for f in files]

    if args.format == "json":
        print(json.dumps(reports, indent=2))
    elif args.format == "sarif":
        print(to_sarif(reports))
    elif args.format == "table":
        print(to_table_report(reports))
    else:
        print(to_html_report(reports))

    total_errors = sum(int(r["errorCount"]) for r in reports)
    total_warnings = sum(int(r["warningCount"]) for r in reports)
    if args.fail_on == "error" and total_errors > 0:
        return 1
    if args.fail_on == "warning" and (total_errors + total_warnings) > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
