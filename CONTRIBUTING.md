# Contributing to CivicAccess WCAG 2.2 Auditor

Community contributors are welcome! Help expand WCAG 2.2 rule coverage, add ARIA landmark checks, or contribute localized accessibility templates.

1. Fork and create a feature branch (`git checkout -b feat/new-wcag-rule`).
2. Run `PYTHONPATH=src python -m unittest discover -s tests -v`.
3. Add test cases covering both compliant and non-compliant HTML snippets.
4. Submit a Pull Request referencing the WCAG Success Criterion (e.g., `2.4.7 Focus Visible`).
