# Changelog

## [1.2.0] - 2026-12-12
### Added
- `--format table` executive Markdown/terminal scorecard emitter (`to_table_report()`).
- Non-root `Dockerfile`, `docs/adr/0001-wcag22-sarif-pipeline.md`, and custom SVG pipeline diagram.

## [1.1.0] - 2026-12-12
### Added
- **WCAG 2.4.4 (`LINK_GENERIC_TEXT`):** Flags non-descriptive anchor text (`"click here"`, `"read more"`, `"here"`, `"more"`, `"learn more"`, `"link"`) lacking clear link purpose for screen reader users.
- Unit tests verifying `LINK_GENERIC_TEXT` detection alongside existing WCAG 2.2 AA rules.

## [1.0.0] - 2026-12-11
### Added
- Initial release with HTML AST auditing (`1.1.1`, `1.3.1`, `1.4.3`, `2.4.2`, `3.1.1`, `4.1.2`), sRGB contrast math, SARIF 2.1.0 & HTML reporters, CLI, and reusable GitHub Action.
