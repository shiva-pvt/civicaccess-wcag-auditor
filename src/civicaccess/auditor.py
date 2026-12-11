"""HTML accessibility AST auditor aligned with WCAG 2.2 AA rules."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from html.parser import HTMLParser
import re

from civicaccess.contrast import meets_wcag_aa

STYLE_COLOR_RE = re.compile(r"(?:^|;)\s*color\s*:\s*(#[0-9a-fA-F]{3,6})", re.IGNORECASE)
STYLE_BG_RE = re.compile(r"(?:^|;)\s*background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})", re.IGNORECASE)
GENERIC_LINK_TEXTS = frozenset({"click here", "here", "read more", "more", "learn more", "link"})


@dataclass(frozen=True)
class Finding:
    rule_id: str
    wcag_sc: str
    severity: str
    line: int
    message: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class _AuditHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.findings: list[Finding] = []
        self.has_html_lang = False
        self.has_title = False
        self.has_main_landmark = False
        self.headings: list[tuple[int, int]] = []
        self.label_for_ids: set[str] = set()
        self.inputs: list[tuple[int, dict[str, str]]] = []
        self._active_interactive: list[tuple[str, int, dict[str, str], list[str]]] = []
        self._in_title = False
        self._title_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "").strip() for k, v in attrs}
        line, _ = self.getpos()

        if tag == "html":
            if attr_map.get("lang"):
                self.has_html_lang = True
        elif tag == "title":
            self._in_title = True
        elif tag == "main" or attr_map.get("role") == "main":
            self.has_main_landmark = True
        elif tag == "label" and attr_map.get("for"):
            self.label_for_ids.add(attr_map["for"])
        elif tag in {"input", "select", "textarea"}:
            if attr_map.get("type", "").lower() not in {"hidden", "submit", "button", "reset"}:
                self.inputs.append((line, attr_map))
        elif tag == "img":
            decorative = attr_map.get("role") == "presentation" or attr_map.get("aria-hidden") == "true"
            if "alt" not in attr_map and not decorative:
                self.findings.append(
                    Finding(
                        rule_id="IMG_MISSING_ALT",
                        wcag_sc="1.1.1",
                        severity="error",
                        line=line,
                        message="<img> element is missing an alt attribute.",
                    )
                )
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.append((int(tag[1]), line))
        elif tag in {"a", "button"}:
            self._active_interactive.append((tag, line, attr_map, []))

        style = attr_map.get("style", "")
        if style:
            fg_match = STYLE_COLOR_RE.search(style)
            bg_match = STYLE_BG_RE.search(style)
            if fg_match and bg_match:
                try:
                    ok, ratio = meets_wcag_aa(fg_match.group(1), bg_match.group(1))
                    if not ok:
                        self.findings.append(
                            Finding(
                                rule_id="LOW_CONTRAST_INLINE",
                                wcag_sc="1.4.3",
                                severity="error",
                                line=line,
                                message=(
                                    f"Inline contrast ratio {ratio}:1 ({fg_match.group(1)} on "
                                    f"{bg_match.group(1)}) is below WCAG AA 4.5:1."
                                ),
                            )
                        )
                except ValueError:
                    pass

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_text.append(data)
        if self._active_interactive:
            self._active_interactive[-1][3].append(data)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self._in_title = False
            if "".join(self._title_text).strip():
                self.has_title = True
        elif tag in {"a", "button"} and self._active_interactive:
            open_tag, line, attr_map, text_chunks = self._active_interactive.pop()
            if open_tag == tag:
                accessible_name = "".join(text_chunks).strip() or attr_map.get("aria-label", "")
                if not accessible_name:
                    self.findings.append(
                        Finding(
                            rule_id="EMPTY_INTERACTIVE_NAME",
                            wcag_sc="4.1.2",
                            severity="error",
                            line=line,
                            message=f"<{tag}> has no visible text or aria-label.",
                        )
                    )
                elif open_tag == "a" and accessible_name.lower() in GENERIC_LINK_TEXTS:
                    self.findings.append(
                        Finding(
                            rule_id="LINK_GENERIC_TEXT",
                            wcag_sc="2.4.4",
                            severity="warning",
                            line=line,
                            message=f"<a> text {accessible_name!r} lacks descriptive link purpose.",
                        )
                    )


def audit_html(html_content: str, *, source: str = "<memory>") -> dict[str, object]:
    """Audits HTML content and returns structured findings and a 0-100 score."""
    parser = _AuditHTMLParser()
    parser.feed(html_content)
    parser.close()

    findings = list(parser.findings)

    if not parser.has_html_lang:
        findings.append(
            Finding("MISSING_HTML_LANG", "3.1.1", "error", 1, "<html> element lacks a non-empty lang attribute.")
        )
    if not parser.has_title:
        findings.append(
            Finding("MISSING_DOCUMENT_TITLE", "2.4.2", "warning", 1, "Document lacks a non-empty <title>.")
        )
    if not parser.has_main_landmark:
        findings.append(
            Finding("MISSING_MAIN_LANDMARK", "1.3.1", "warning", 1, "Document lacks a <main> landmark or role='main'.")
        )

    prev_level = 0
    for level, line in parser.headings:
        if prev_level and level > prev_level + 1:
            findings.append(
                Finding(
                    "HEADING_ORDER_SKIP",
                    "1.3.1",
                    "warning",
                    line,
                    f"Heading level jumped from <h{prev_level}> to <h{level}>.",
                )
            )
        prev_level = level

    for line, attr_map in parser.inputs:
        input_id = attr_map.get("id", "")
        has_label = bool(attr_map.get("aria-label") or attr_map.get("aria-labelledby")) or (
            bool(input_id) and input_id in parser.label_for_ids
        )
        if not has_label:
            findings.append(
                Finding(
                    "UNLABELED_FORM_CONTROL",
                    "1.3.1",
                    "error",
                    line,
                    "Form control lacks an associated <label for=...> or aria-label.",
                )
            )

    penalty = sum(15 if f.severity == "error" else 5 for f in findings)
    score = max(0, 100 - penalty)
    return {
        "source": source,
        "score": score,
        "errorCount": sum(1 for f in findings if f.severity == "error"),
        "warningCount": sum(1 for f in findings if f.severity == "warning"),
        "findings": [f.to_dict() for f in findings],
    }
