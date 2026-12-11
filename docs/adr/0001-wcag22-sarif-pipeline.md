# ADR-0001: Zero-Dependency HTML AST & SARIF 2.1.0 Compliance Pipeline

- **Status:** Accepted
- **Date:** 2026-12-12
- **Author:** Gnanashiva K P (`@shiva-pvt`)

## Context
Municipal websites, NGOs, and student-run civic portals often ship regressions in color contrast, heading structure, and missing form labels without automated CI accessibility gates—because headless-browser scanners are slow and heavy in GitHub Actions.

## Decision
1. **Standard-Library HTML AST + Exact sRGB Math:** Implement WCAG 2.2 parsing and relative luminance contrast calculations (`4.5:1` AA) in pure Python 3.11 (`html.parser`) so audits execute in milliseconds with zero external runtime dependencies.
2. **SARIF 2.1.0 + Executive Table Output:** Emit GitHub Code Scanning SARIF alongside human-readable Markdown/terminal scorecards (`--format table`) and HTML reports.

## Consequences
- **Positive:** Sub-second CI execution, native GitHub Security tab integration, and easy adoption via `shiva-pvt/civicaccess-wcag-auditor@v1`.
- **Trade-off:** Evaluates static HTML and inline CSS styles; dynamic client-rendered DOM mutations remain complementary to headless browser audits.
