# CivicAccess WCAG 2.2 Auditor

<p align="left">
  <img src="https://img.shields.io/badge/Community_Project-%232-10B981?style=flat-square" alt="Community Project"/>
  <img src="https://img.shields.io/badge/WCAG-2.2_AA-0EA5E9?style=flat-square" alt="WCAG 2.2 AA"/>
  <img src="https://img.shields.io/badge/SARIF-2.1.0-8B5CF6?style=flat-square" alt="SARIF 2.1.0"/>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+"/>
</p>

**CivicAccess WCAG 2.2 Auditor** is an open-source accessibility verification CLI and reusable **GitHub Action** designed for **NGOs, university portals, civic dashboards, and community web projects**. It audits HTML templates for WCAG 2.2 AA violations and exports **SARIF 2.1.0** alerts for GitHub Code Scanning alongside standalone HTML and JSON reports.

## Architecture

```mermaid
flowchart LR
  HTML["HTML / Static Site"] --> Parser["HTML AST Auditor (auditor.py)"]
  Parser --> Contrast["sRGB Relative Luminance Solver (contrast.py)"]
  Parser --> Rules["WCAG 2.2 Rules (1.1.1, 1.3.1, 1.4.3, 2.4.2, 3.1.1, 4.1.2)"]
  Rules --> Reporters["JSON · SARIF 2.1.0 · HTML Report"]
```

## Rules Implemented
- **WCAG 1.1.1 (`IMG_MISSING_ALT`):** Images missing descriptive `alt` text (respecting decorative `role="presentation"` / `aria-hidden="true"`).
- **WCAG 1.3.1 (`UNLABELED_FORM_CONTROL`, `HEADING_ORDER_SKIP`, `MISSING_MAIN_LANDMARK`):** Form inputs lacking `<label for=...>`, skipped heading hierarchy levels, missing `<main>` landmark.
- **WCAG 1.4.3 (`LOW_CONTRAST_INLINE`):** Exact sRGB relative luminance contrast ratio verification against the `4.5:1` AA threshold.
- **WCAG 2.4.2 & 3.1.1 (`MISSING_DOCUMENT_TITLE`, `MISSING_HTML_LANG`):** Document metadata required by screen readers.
- **WCAG 4.1.2 (`EMPTY_INTERACTIVE_NAME`):** Buttons and anchors without accessible text or `aria-label`.

## Quickstart

```bash
git clone https://github.com/shiva-pvt/civicaccess-wcag-auditor.git
cd civicaccess-wcag-auditor
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m civicaccess.cli --path examples/accessible_portal.html --format json
```

## Use as a GitHub Action

```yaml
- uses: shiva-pvt/civicaccess-wcag-auditor@v1
  with:
    path: ./public
    format: sarif
    fail-on: error
```
