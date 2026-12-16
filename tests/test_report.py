# SPDX-License-Identifier: GPL-3.0-or-later
# Prüft die Berichtserzeugung, die HTML-Ausgabe und den Skripthash für die Web-CSP.
# Methoden von DesktopReportTests:
#   - test_build_rejects_input_as_output
#   - test_failed_replace_preserves_existing_report
#   - test_input_size_limit_preserves_existing_report
#   - test_default_input_size_limit_accepts_exactly_72_mib
#   - test_report_lists_basename_without_local_path
#   - test_toc_groups_paths_and_links_parent_tables
#   - test_default_table_limit_accepts_25560_tables_per_file
#   - test_build_offers_matching_review_export_next_to_output
#   - test_parameters_compare_each_file_and_list_unmatched_keys
#   - test_three_column_parameters_match_table_and_field
#   - test_repeated_fields_keep_order_across_tables_and_files
#   - test_invalid_parameter_rows_report_line_numbers
# Methoden von RenderSummaryMetricsTests:
#   - test_diff_combines_different_and_missing_rows
#   - test_report_contains_pdf_and_csv_exports
#   - test_embedded_script_matches_web_csp_hash

import base64
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from tablediff.assets import REPORT_JS
from tablediff.core import ParseLimitError, ParseLimits
from tablediff.report import build_report, build_report_html, render_summary_metrics


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class DesktopReportTests(TestCase):
    source = PROJECT_ROOT / "testdata" / "tablediff_ui5_a.html"

    def test_build_rejects_input_as_output(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / self.source.name
            contents = self.source.read_bytes()
            path.write_bytes(contents)
            with self.assertRaisesRegex(ValueError, "Eingabedatei überschreiben"):
                build_report([path], path, "Codeplug\\")
            self.assertEqual(contents, path.read_bytes())

    def test_failed_replace_preserves_existing_report(self) -> None:
        with TemporaryDirectory() as directory:
            output = Path(directory) / "report.html"
            output.write_text("Alter Report", encoding="utf-8")
            with patch.object(Path, "replace", side_effect=PermissionError):
                with self.assertRaises(PermissionError):
                    build_report([self.source], output, "Codeplug\\")
            self.assertEqual("Alter Report", output.read_text(encoding="utf-8"))
            self.assertEqual([output], list(Path(directory).iterdir()))

    def test_input_size_limit_preserves_existing_report(self) -> None:
        with TemporaryDirectory() as directory:
            output = Path(directory) / "report.html"
            output.write_text("Alter Report", encoding="utf-8")
            limits = ParseLimits(16, 10, 10, 10, 10)
            with self.assertRaises(ParseLimitError):
                build_report([self.source], output, "Codeplug\\", limits)
            self.assertEqual("Alter Report", output.read_text(encoding="utf-8"))

    def test_default_input_size_limit_accepts_exactly_72_mib(self) -> None:
        with TemporaryDirectory() as directory:
            source = Path(directory) / self.source.name
            output = Path(directory) / "report.html"
            file_size = 72 * 1024 * 1024
            contents = self.source.read_bytes() + b"\n<!--"
            source.write_bytes(contents.ljust(file_size - 3) + b"-->")

            with patch.dict("os.environ", clear=True):
                build_report([source], output, "Codeplug\\")
                self.assertTrue(output.is_file())
                with source.open("ab") as input_file:
                    input_file.write(b" ")
                with self.assertRaisesRegex(ParseLimitError, "Eingabedatei ist zu gross"):
                    build_report([source], output, "Codeplug\\")

    def test_report_lists_basename_without_local_path(self) -> None:
        report = build_report_html([self.source], "Codeplug\\")
        self.assertIn(f">{self.source.name}</span>", report)
        self.assertNotIn(str(self.source), report)

    def test_toc_groups_paths_and_links_parent_tables(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "baum.html"
            path.write_text("".join(
                f"<table><tr><td>Codeplug\\{name}</td></tr></table><table></table>"
                for name in (r"A &amp; B\&lt;Eins&gt;", "Andere", "A &amp; B", r"A &amp; B\Zwei")
            ), encoding="utf-8")
            report = build_report_html([path], "Codeplug\\")

        tree = report.split("<ul id='toc-list'", 1)[1].split("</section>", 1)[0]
        self.assertEqual(1, tree.count("<details><summary>Codeplug</summary>"))
        self.assertEqual(1, tree.count("<details><summary>A &amp; B</summary>"))
        self.assertIn(">Zur Tabelle A &amp; B</a>", tree)
        self.assertIn(">&lt;Eins&gt;</a>", tree)
        self.assertIn(">Zwei</a>", tree)
        self.assertEqual(1, report.count("data-toc-open='true'"))
        self.assertEqual(1, report.count("data-toc-open='false'"))
        self.assertCountEqual(
            re.findall(r"data-jump='([^']+)'", tree),
            re.findall(r"class='codeplug-table ui5-panel' id='([^']+)'", report),
        )
        self.assertIn(r"class='summary-title'>Codeplug\A &amp; B\&lt;Eins&gt;</span>", report)

    def test_default_table_limit_accepts_25560_tables_per_file(self) -> None:
        with TemporaryDirectory() as directory:
            source = Path(directory) / self.source.name
            output = Path(directory) / "report.html"
            table = b"<table><tr><td>Test</td></tr></table>"
            source.write_bytes(table * 25560)

            build_report([source], output, "Codeplug\\")
            self.assertTrue(output.is_file())
            with source.open("ab") as input_file:
                input_file.write(table)
            with self.assertRaisesRegex(ParseLimitError, "zu viele Tabellen"):
                build_report([source], output, "Codeplug\\")

    def test_build_offers_matching_review_export_next_to_output(self) -> None:
        with TemporaryDirectory() as directory:
            output = Path(directory) / "Vergleich & Prüfung.html"
            review_file = output.with_suffix(".json")
            build_report([self.source], output, "Codeplug\\")
            report = output.read_text(encoding="utf-8")
            self.assertNotIn("Passende Prüfvermerk-Datei gefunden", report)
            comparison_id = re.search(r"data-comparison-id='([0-9a-f]+)'", report)[1]
            row_id = re.search(r"data-review-id='([0-9a-f]+)'", report)[1]
            review = {
                "version": 1,
                "comparisonId": comparison_id,
                "notes": [{"id": row_id, "comment": "Interne Notiz", "checked": True}],
            }
            review_file.write_text(json.dumps(review), encoding="utf-8")

            build_report([self.source], output, "Codeplug\\")
            report = output.read_text(encoding="utf-8")
            self.assertIn("Passende Prüfvermerk-Datei gefunden", report)
            self.assertIn("<strong>Vergleich &amp; Prüfung.json</strong>", report)
            self.assertNotIn("Interne Notiz", report)

            review["comparisonId"] = "anderer Vergleich"
            review_file.write_text(json.dumps(review), encoding="utf-8")
            build_report([self.source], output, "Codeplug\\")
            self.assertNotIn(
                "Passende Prüfvermerk-Datei gefunden", output.read_text(encoding="utf-8")
            )

    def test_parameters_compare_each_file_and_list_unmatched_keys(self) -> None:
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            first, second = folder / "first.html", folder / "second.html"
            table = "<table><tr><td>Codeplug\\General</td></tr></table><table>"
            rows = (
                "<tr><td>1</td><td>Exact</td><td>A, B</td></tr>"
                "<tr><td>2</td><td>Case</td><td>hello</td></tr>"
            )
            first.write_text(
                table + rows + "<tr><td>3</td><td>Empty</td><td></td></tr></table>",
                encoding="utf-8",
            )
            second.write_text(table + rows + "</table>", encoding="utf-8")
            parameters = folder / "parameters.csv"
            parameters.write_text(
                'Codeplug\\General/Exact,"A, B"\n'
                'Codeplug\\General/Case,Hello\n'
                'Codeplug\\General/Empty,\n'
                'Codeplug\\General/<unknown>,x\n',
                encoding="utf-8-sig",
            )

            report = build_report_html(
                [first, second], "Codeplug\\", parameter_file=parameters
            )

            self.assertIn("id='parameter-filter'", report)
            self.assertEqual(3, report.count("data-parameter='true'"))
            self.assertEqual(1, report.count("class='parameter-badge parameter-match'"))
            self.assertEqual(2, report.count("class='parameter-badge parameter-mismatch'"))
            self.assertEqual(2, report.count("title='Weicht vom Sollwert ab'"))
            self.assertEqual(1, report.count("title='Wert fehlt'"))
            self.assertIn("Sollwert: <code>A, B</code>", report)
            self.assertIn("<li>Codeplug\\General/&lt;unknown&gt;</li>", report)

    def test_three_column_parameters_match_table_and_field(self) -> None:
        rows = [
            ("Grundfunktionen ", "Direktmodus (DMO) Einzelruf im Wechselsprechmodus", "False"),
            ("Grundfunktionen ", "Unterstützung für BSI-SIM", "True"),
            ("Grundfunktionen ", "RUA/RUI", "False"),
            ("Sicherheit", "MS-Authentisierung", "True"),
            ("Sicherheit", "MS Gegenseitige Authentisierung", "True"),
        ]
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input.html"
            parameters = source.with_suffix(".csv")
            tables = []
            for name in ("Grundfunktionen", "Sicherheit"):
                tables.append(f"<table><tr><td>Codeplug\\{name}</td></tr></table><table>")
                for index, (table, field, value) in enumerate(rows, 1):
                    if table.strip() == name:
                        tables.append(f"<tr><td>{index}</td><td>{field}</td><td>{value}</td></tr>")
                tables.append("</table>")
            source.write_text("".join(tables), encoding="utf-8")
            for delimiter in (",", ";", "\t"):
                with self.subTest(delimiter=delimiter):
                    parameters.write_text(
                        "\n".join(delimiter.join(row) for row in rows), encoding="utf-8-sig"
                    )
                    report = build_report_html([source], "Codeplug\\", parameter_file=parameters)
                    self.assertEqual(5, report.count("class='parameter-badge parameter-match'"))
                    self.assertNotIn("CSV-Schlüssel ohne Treffer", report)

    def test_repeated_fields_keep_order_across_tables_and_files(self) -> None:
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            first, second = folder / "first.html", folder / "second.html"
            heading = "<table><tr><td>Codeplug\\Test</td></tr></table>"
            block = (
                heading + "<table><tr><td>1</td><td>Mode</td><td>On</td></tr>"
                "<tr><td>2</td><td>Mode</td><td>On</td></tr>"
                "<tr><td>3</td><td>Base</td><td>0</td></tr></table>"
            )
            tail = (
                heading + "<table><tr><td>1</td><td>Mode</td><td>Off</td></tr>"
                "<tr><td>2</td><td>Base</td><td>1</td></tr></table>"
            )
            first.write_text(block + tail, encoding="utf-8")
            second.write_text(block, encoding="utf-8")
            parameters = folder / "parameters.csv"
            parameters.write_text(
                "Test,Mode,On\nTest,Mode,On\nTest,Base,0\nTest,Mode,Off\n"
                "Test,Base,0\nTest,Mode,On\n",
                encoding="utf-8",
            )
            report = build_report_html([first, second], "Codeplug\\", parameter_file=parameters)
            self.assertEqual(5, len(set(re.findall(r"data-review-id='([0-9a-f]+)'", report))))
            self.assertEqual(3, report.count("class='parameter-badge parameter-match'"))
            self.assertEqual(2, report.count("class='parameter-badge parameter-mismatch'"))
            self.assertEqual(2, report.count("title='Wert fehlt'"))
            self.assertEqual(1, report.count("title='Weicht vom Sollwert ab'"))
            self.assertIn("<td>Mode [3]</td>", report)
            self.assertIn("Sollwert: <code>Off</code>", report)
            self.assertIn("CSV-Schlüssel ohne Treffer (1)", report)
            self.assertIn("<li>Test/Mode [4]</li>", report)

    def test_invalid_parameter_rows_report_line_numbers(self) -> None:
        with TemporaryDirectory() as directory:
            parameters = Path(directory) / "parameters.csv"
            for row, message in (
                ("Table/Key", "zwei Spalten"),
                ("Table/Key,value,extra", "zwei Spalten"),
                ("Table,Key,extra,more", "drei Spalten"),
                ("Table, ,value", "Feldbezeichnung"),
                (" ,Key,value", "Tabellenname"),
            ):
                with self.subTest(row=row):
                    first = "Table/Key,value" if row.startswith("Table/") else "Table,Key,value"
                    parameters.write_text(f"{first}\n{row}\n", encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, f"Zeile 2.*{message}"):
                        build_report_html(
                            [self.source], "Codeplug\\", parameter_file=parameters
                        )


class RenderSummaryMetricsTests(TestCase):
    def test_diff_combines_different_and_missing_rows(self) -> None:
        metrics = render_summary_metrics(
            "table-1",
            Counter(same=4, different=2, missing=3),
        )

        self.assertIn("data-status='diff'", metrics)
        self.assertIn("5 Diff</button>", metrics)
        self.assertEqual(4, metrics.count("aria-pressed='false'"))

    def test_report_contains_pdf_and_csv_exports(self) -> None:
        report = build_report_html(
            [
                PROJECT_ROOT / "testdata" / "tablediff_ui5_a.html",
                PROJECT_ROOT / "testdata" / "tablediff_ui5_b.html",
            ],
            "Codeplug\\",
        )

        self.assertIn("data-action='export-pdf'", report)
        self.assertIn("data-action='export-csv'", report)
        self.assertIn("id='export-visible-only'", report)
        self.assertEqual(4, report.count("class='export-status-filter'"))
        self.assertIn("value='same' checked", report)
        self.assertIn("value='different' checked", report)
        self.assertIn("value='missing' checked", report)
        self.assertIn("value='diff'>Diff", report)
        self.assertNotIn("id='export-visible-only' type='checkbox' checked", report)
        self.assertIn("data-file-name='tablediff_ui5_a.html'", report)
        self.assertIn("function exportPdf()", report)
        self.assertIn("function exportCsv()", report)
        self.assertIn("function statusMatchesFilter", report)
        self.assertIn("activeStatuses.some", report)
        self.assertIn("function selectedExportStatuses", report)
        self.assertIn("function rowMatchesExport", report)
        self.assertIn("document.querySelectorAll('details.codeplug-table')", report)
        self.assertIn("filterStatus==='diff'", report)
        self.assertEqual(4, report.count("global-filter-button' data-status="))
        self.assertIn("function filterAllTables", report)
        self.assertIn("function applyStatusesToTable", report)
        self.assertIn("id='hide-empty-tables' type='checkbox'>", report)
        self.assertEqual(1, report.count("id='no-visible-tables' role='status' hidden"))
        self.assertIn("@media print", report)
        self.assertIn("class='ui5-section ui5-panel toc-panel'", report)
        self.assertIn("<details class='toc-details'>", report)
        self.assertNotIn("<details class='toc-details' open>", report)
        self.assertIn("if(/^[=+@-]/.test(text))", report)

    def test_embedded_script_matches_web_csp_hash(self) -> None:
        report = build_report_html(
            [PROJECT_ROOT / "testdata" / "tablediff_ui5_a.html"],
            "Codeplug\\",
        )
        embedded_script = report.partition("<script>")[2].partition("</script>")[0]

        expected_hash = base64.b64encode(
            hashlib.sha256(REPORT_JS.encode()).digest()
        ).decode()
        embedded_hash = base64.b64encode(
            hashlib.sha256(embedded_script.encode()).digest()
        ).decode()

        self.assertEqual(REPORT_JS, embedded_script)
        self.assertEqual(expected_hash, embedded_hash)
