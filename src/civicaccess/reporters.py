"""SARIF 2.1.0 and HTML report emitters for CivicAccess audits."""

from __future__ import annotations

import html
import json


def to_sarif(audit_results: list[dict[str, object]]) -> str:
    """Converts audit results into a SARIF 2.1.0 payload for GitHub Code Scanning."""
    results = []
    for report in audit_results:
        source = str(report["source"])
        for finding in report["findings"]:  # type: ignore[index]
            results.append(
                {
                    "ruleId": finding["rule_id"],
                    "level": "error" if finding["severity"] == "error" else "warning",
                    "message": {
                        "text": f"[WCAG {finding['wcag_sc']}] {finding['message']}"
                    },
                    "locations": [
                        {
                            "physicalLocation": {
                                "artifactLocation": {"uri": source},
                                "region": {"startLine": int(finding["line"])},
                            }
                        }
                    ],
                }
            )

    sarif = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "CivicAccess WCAG 2.2 Auditor",
                        "informationUri": "https://github.com/shiva-pvt/civicaccess-wcag-auditor",
                    }
                },
                "results": results,
            }
        ],
    }
    return json.dumps(sarif, indent=2)


def to_html_report(audit_results: list[dict[str, object]]) -> str:
    """Renders an accessible standalone HTML summary report."""
    sections = []
    for report in audit_results:
        rows = "".join(
            f"<tr><td>{html.escape(str(f['severity']).upper())}</td>"
            f"<td>{html.escape(str(f['rule_id']))}</td>"
            f"<td>WCAG {html.escape(str(f['wcag_sc']))}</td>"
            f"<td>Line {int(f['line'])}</td>"
            f"<td>{html.escape(str(f['message']))}</td></tr>"
            for f in report["findings"]  # type: ignore[index]
        )
        body_rows = rows or '<tr><td colspan="5">No accessibility issues detected.</td></tr>'
        sections.append(
            f"<section><h2>{html.escape(str(report['source']))} — Score: {report['score']}/100</h2>"
            f"<table><thead><tr><th>Severity</th><th>Rule</th><th>Standard</th><th>Line</th><th>Message</th></tr></thead>"
            f"<tbody>{body_rows}</tbody></table></section>"
        )
    return (
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        "<title>CivicAccess WCAG 2.2 Report</title>"
        "<style>body{font-family:system-ui,sans-serif;background:#0f172a;color:#f8fafc;padding:2rem;}"
        "table{width:100%;border-collapse:collapse;margin-bottom:2rem;}"
        "th,td{border:1px solid #334155;padding:.6rem;text-align:left;}</style></head>"
        f"<body><main><h1>CivicAccess WCAG 2.2 AA Audit</h1>{''.join(sections)}</main></body></html>"
    )


def to_table_report(audit_results: list[dict[str, object]]) -> str:
    """Renders an executive Markdown/terminal scorecard for CI logs and PR summaries."""
    lines = ["| Source | Score | Errors | Warnings | Status |", "| :--- | :---: | :---: | :---: | :--- |"]
    for r in audit_results:
        status = "PASS" if int(r["errorCount"]) == 0 else "FAIL"
        lines.append(f"| {r['source']} | {r['score']}/100 | {r['errorCount']} | {r['warningCount']} | {status} |")
    return "\n".join(lines)


def to_csv_report(audit_results: list[dict[str, object]]) -> str:
    """Renders findings as CSV rows (source,severity,rule_id,wcag_sc,line,message)."""
    rows = ["source,severity,rule_id,wcag_sc,line,message"]
    for report in audit_results:
        src = str(report["source"]).replace('"', '""')
        for f in report["findings"]:  # type: ignore[index]
            msg = str(f["message"]).replace('"', '""')
            rows.append(
                f'"{src}",{f["severity"]},{f["rule_id"]},{f["wcag_sc"]},{int(f["line"])},"{msg}"'
            )
    return "\n".join(rows)
