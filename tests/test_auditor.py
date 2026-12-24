"""Unit and CLI tests for CivicAccess WCAG 2.2 Auditor."""

import json
from pathlib import Path
import tempfile
import unittest

from civicaccess.auditor import audit_html
from civicaccess.cli import main as cli_main
from civicaccess.contrast import contrast_ratio, meets_wcag_aa, meets_wcag_aaa
from civicaccess.reporters import to_csv_report, to_html_report, to_sarif, to_table_report


class TestContrastMath(unittest.TestCase):
    def test_black_on_white_is_21_to_1(self) -> None:
        self.assertEqual(contrast_ratio("#000000", "#FFFFFF"), 21.0)
        ok, ratio = meets_wcag_aa("#0F172A", "#FFFFFF")
        self.assertTrue(ok)
        self.assertGreater(ratio, 15.0)

    def test_low_contrast_fails_wcag_aa(self) -> None:
        ok, ratio = meets_wcag_aa("#94A3B8", "#CBD5E1")
        self.assertFalse(ok)
        self.assertLess(ratio, 4.5)

    def test_wcag_aaa_contrast_thresholds(self) -> None:
        ok_normal, ratio = meets_wcag_aaa("#767676", "#FFFFFF")
        self.assertFalse(ok_normal)
        self.assertGreaterEqual(ratio, 4.5)
        ok_large, _ = meets_wcag_aaa("#767676", "#FFFFFF", large_text=True)
        self.assertTrue(ok_large)


class TestHtmlAuditor(unittest.TestCase):
    def test_accessible_sample_scores_100(self) -> None:
        sample = Path(__file__).resolve().parent.parent / "examples" / "accessible_portal.html"
        report = audit_html(sample.read_text(encoding="utf-8"), source=str(sample))
        self.assertEqual(report["score"], 100)
        self.assertEqual(report["errorCount"], 0)
        self.assertEqual(report["warningCount"], 0)

    def test_detects_missing_alt_lang_label_heading_skip_and_contrast(self) -> None:
        bad_html = """
        <html>
          <body>
            <h1>Title</h1>
            <h3>Skipped H2</h3>
            <img src="hero.png">
            <input type="text" id="email">
            <button></button>
            <a href="/guide">click here</a>
            <p style="color: #999999; background-color: #AAAAAA;">Unreadable</p>
          </body>
        </html>
        """
        report = audit_html(bad_html, source="bad.html")
        rule_ids = {f["rule_id"] for f in report["findings"]}
        self.assertIn("MISSING_HTML_LANG", rule_ids)
        self.assertIn("HEADING_ORDER_SKIP", rule_ids)
        self.assertIn("IMG_MISSING_ALT", rule_ids)
        self.assertIn("UNLABELED_FORM_CONTROL", rule_ids)
        self.assertIn("EMPTY_INTERACTIVE_NAME", rule_ids)
        self.assertIn("LINK_GENERIC_TEXT", rule_ids)
        self.assertIn("LOW_CONTRAST_INLINE", rule_ids)

    def test_sarif_and_html_reporters_and_cli(self) -> None:
        sample = Path(__file__).resolve().parent.parent / "examples" / "accessible_portal.html"
        report = audit_html(sample.read_text(encoding="utf-8"), source="accessible_portal.html")
        sarif = json.loads(to_sarif([report]))
        self.assertEqual(sarif["version"], "2.1.0")
        html_out = to_html_report([report])
        self.assertIn("CivicAccess WCAG 2.2 AA Audit", html_out)
        table_out = to_table_report([report])
        self.assertIn("| 100/100 |", table_out)
        exit_code = cli_main(["--path", str(sample), "--format", "table"])
        self.assertEqual(exit_code, 0)

    def test_cli_fail_on_gate_blocks_violations(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_file = Path(tmpdir) / "broken.html"
            bad_file.write_text("<html><body><img src='x.png'></body></html>", encoding="utf-8")
            self.assertEqual(cli_main(["--path", str(bad_file), "--format", "sarif", "--fail-on", "error"]), 1)
            self.assertEqual(cli_main(["--path", str(bad_file), "--format", "json", "--fail-on", "none"]), 0)

    def test_csv_reporter_outputs_findings(self) -> None:
        report = audit_html("<html><body><img src='x.png'></body></html>", source="x.html")
        csv_text = to_csv_report([report])
        self.assertIn("source,severity,rule_id,wcag_sc,line,message", csv_text)
        self.assertIn("IMG_MISSING_ALT", csv_text)


if __name__ == "__main__":
    unittest.main()
