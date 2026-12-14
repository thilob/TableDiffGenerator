# SPDX-License-Identifier: GPL-3.0-or-later
# Prüft das Flask-Portal, Uploadgrenzen und Ausgaben des Vergleichsendpunkts.
# Methoden von WebAppTests:
#   - setUp
#   - test_portal_offers_four_file_inputs
#   - test_configured_form_limits
#   - test_invalid_environment_limits
#   - test_compare_accepts_four_files
#   - test_compare_accepts_four_files_at_the_size_limit_with_parameters
#   - test_compare_rejects_more_than_four_files
#   - test_compare_allows_tables_above_the_old_cell_limit
#   - test_compare_accepts_three_column_parameter_csv
#   - test_compare_enforces_configured_report_limit

import os
from io import BytesIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from Docker.web_app import MAX_FILES, app, get_int_env
from tablediff import APP_VERSION


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class WebAppTests(TestCase):
    def setUp(self) -> None:
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_portal_offers_four_file_inputs(self) -> None:
        response = self.client.get("/")
        page = response.get_data(as_text=True)

        self.assertEqual(4, MAX_FILES)
        self.assertEqual(4, page.count('name="files"'))
        self.assertIn('name="parameters"', page)
        self.assertIn(f"Webportal {APP_VERSION}", page)

    @patch("Docker.web_app.MAX_FILES", 5)
    @patch("Docker.web_app.MAX_TABLE_MARKER_CHARS", 3)
    def test_configured_form_limits(self) -> None:
        page = self.client.get("/").get_data(as_text=True)
        self.assertEqual(5, page.count('name="files"'))
        self.assertIn('maxlength="3" value=""', page)
        for count, marker, status in [(5, "abc", 200), (6, "abc", 400), (1, "abcd", 400)]:
            with self.subTest(count=count, marker=marker):
                uploads = [(BytesIO(b"<html></html>"), f"{i}.html") for i in range(count)]
                response = self.client.post(
                    "/compare", data={"files": uploads, "table_marker": marker}
                )
                self.assertEqual(status, response.status_code)

    def test_invalid_environment_limits(self) -> None:
        for value in ("0", "-1", "1.5", ""):
            with self.subTest(value=value), patch.dict(os.environ, MAX_FILES=value):
                with self.assertRaisesRegex(RuntimeError, "MAX_FILES"):
                    get_int_env("MAX_FILES", 4)

    def test_compare_accepts_four_files(self) -> None:
        source = (PROJECT_ROOT / "testdata" / "tablediff_ui5_a.html").read_bytes()
        uploads = [(BytesIO(source), f"input-{index}.html") for index in range(4)]

        response = self.client.post(
            "/compare",
            data={"files": uploads, "table_marker": "Codeplug\\"},
            content_type="multipart/form-data",
        )

        self.assertEqual(200, response.status_code)
        self.assertIn("4</span><span class='ui5-kpi-label'>Dateien", response.get_data(as_text=True))

    def test_compare_accepts_four_files_at_the_size_limit_with_parameters(self) -> None:
        source = (PROJECT_ROOT / "testdata" / "tablediff_ui5_a.html").read_bytes()
        file_size = 72 * 1024 * 1024
        source = (source + b"\n<!--").ljust(file_size - 3) + b"-->"
        uploads = [(BytesIO(source), f"input-{index}.html") for index in range(4)]

        response = self.client.post(
            "/compare",
            data={
                "files": uploads,
                "parameters": (
                    BytesIO(b"Codeplug\\General/Parameter 01-001,8286\n"),
                    "parameters.csv",
                ),
            },
        )

        self.assertEqual(200, response.status_code)
        report = response.get_data(as_text=True)
        self.assertIn("4</span><span class='ui5-kpi-label'>Dateien", report)
        self.assertIn("class='parameter-badge parameter-match'", report)

    def test_compare_rejects_more_than_four_files(self) -> None:
        uploads = [(BytesIO(b"<html></html>"), f"input-{index}.html") for index in range(5)]

        response = self.client.post(
            "/compare",
            data={"files": uploads, "table_marker": "Codeplug\\"},
            content_type="multipart/form-data",
        )

        self.assertEqual(400, response.status_code)
        self.assertIn("Bitte 1 bis 4 HTML-Dateien auswählen.", response.get_data(as_text=True))

    def test_compare_allows_tables_above_the_old_cell_limit(self) -> None:
        table = b"<table><tr>" + b"<td>x</td>" * 100001 + b"</tr></table>"
        response = self.client.post(
            "/compare", data={"files": (BytesIO(table), "input.html")}
        )

        self.assertEqual(200, response.status_code)

    def test_compare_accepts_three_column_parameter_csv(self) -> None:
        source = PROJECT_ROOT / "testdata" / "tablediff_ui5_a.html"
        response = self.client.post(
            "/compare",
            data={
                "files": (BytesIO(source.read_bytes()), source.name),
                "parameters": (
                    BytesIO(b"General ;Parameter 01-001;8286\n"),
                    "parameters.csv",
                ),
            },
        )

        self.assertEqual(200, response.status_code)
        report = response.get_data(as_text=True)
        self.assertIn("class='parameter-badge parameter-match'", report)
        self.assertIn("Sollwert: <code>8286</code>", report)

    def test_compare_enforces_configured_report_limit(self) -> None:
        source = (PROJECT_ROOT / "testdata" / "tablediff_ui5_a.html").read_bytes()
        with patch("Docker.web_app.MAX_REPORT_CHARS", 1024):
            response = self.client.post(
                "/compare", data={"files": (BytesIO(source), "input.html")}
            )

        self.assertEqual(400, response.status_code)
        self.assertIn("Der erzeugte Report ist zu gross.", response.get_data(as_text=True))
