# SPDX-License-Identifier: GPL-3.0-or-later
# Erstellt den HTML-Vergleichsbericht für Desktop und Webportal.
# Größenbegrenzung: desktop_limit, ReportParts mit __init__, append, extend
# und render.
# Inhaltsverzeichnis: TocNode mit render, render_toc.
# Prüfvermerke: review_id, review_rows, matching_review_filename.
# Sollwerte: parameter_delimiter, read_parameters.
# Bericht und Tabellen: build_report_html, render_summary_metrics, render_row.
# Lokales Speichern mit atomarem Dateiaustausch: build_report.

from __future__ import annotations

import csv
import html
import io
import json
import os
import sys
from collections import Counter, OrderedDict
from dataclasses import dataclass, field, replace
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

from .assets import REPORT_CSS, REPORT_JS
from .core import (
    DEFAULT_PARSE_LIMITS as DESKTOP_PARSE_LIMITS,
    ParseLimitError,
    ParseLimits,
    RowKey,
    make_anchor,
    ordered_union,
    parse_codeplug_tables,
    row_status,
    status_counts,
    value_class,
)
from .metadata import APP_NAME

MIB = 1024 * 1024
MAX_REPORT_CHARS = 60 * MIB


def desktop_limit(name: str, default: int, maximum: int = sys.maxsize) -> int:
    raw_value = os.environ.get(name)
    if raw_value is None:
        return default
    try:
        value = int(raw_value)
    except ValueError as error:
        raise ValueError(f"{name} muss eine positive ganze Zahl sein.") from error
    if not 1 <= value <= maximum:
        raise ValueError(f"{name} muss zwischen 1 und {maximum} liegen.")
    return value


class ReportParts:
    def __init__(self, parts: list[str], max_chars: int) -> None:
        self.parts: list[str] = []
        self.size = 0
        self.max_chars = max_chars
        self.extend(parts)

    def append(self, part: str) -> None:
        size = self.size + len(part) + bool(self.parts)
        if size > self.max_chars:
            raise ValueError("Der erzeugte Report ist zu gross.")
        self.parts.append(part)
        self.size = size

    def extend(self, parts: list[str]) -> None:
        for part in parts:
            self.append(part)

    def render(self) -> str:
        return "\n".join(self.parts)


@dataclass
class TocNode:
    children: dict[str, TocNode] = field(default_factory=dict)
    anchor: str = ""

    def render(self, parts: ReportParts) -> None:
        for name, node in self.children.items():
            label = html.escape(name)
            parts.append("<li>")
            if node.children:
                parts.append(f"<details><summary>{label}</summary><ul>")
            if node.anchor:
                anchor = html.escape(node.anchor, quote=True)
                if node.children:
                    parts.append("<li>")
                    label = f"Zur Tabelle {label}"
                parts.append(f"<a href='#{anchor}' data-jump='{anchor}'>{label}</a>")
                if node.children:
                    parts.append("</li>")
            if node.children:
                node.render(parts)
                parts.append("</ul></details>")
            parts.append("</li>")


def render_toc(parts: ReportParts, anchors: dict[str, str]) -> None:
    root = TocNode()
    for title, anchor in anchors.items():
        node = root
        # Bei extrem tiefen Pfaden bleibt der Rest als vollständiger Linktext erhalten.
        segments = title.split("\\", 64)
        if any(not part.strip() for part in segments):
            segments = [title]
        for segment in segments:
            node = node.children.setdefault(segment, TocNode())
        node.anchor = anchor
    parts.append("<ul id='toc-list' class='toc'>")
    root.render(parts)
    parts.append("</ul>")


def review_id(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return sha256(encoded.encode("ascii")).hexdigest()


def review_rows(rows: OrderedDict[RowKey, str]) -> object:
    # Bisherige Vergleichs-IDs bei eindeutigen Feldnamen beibehalten.
    if any(number > 1 for _, number in rows):
        return list(rows.items())
    return {field: value for (field, _), value in rows.items()}


def parameter_delimiter(source: io.StringIO) -> str:
    legacy = None
    for delimiter in (",", ";", "\t"):
        source.seek(0)
        reader = csv.reader(source, delimiter=delimiter, strict=True)
        try:
            row = next((row for row in reader if row), [])
        except csv.Error:
            continue
        if len(row) == 3:
            return delimiter
        if len(row) == 2 and "/" in row[0] and legacy is None:
            legacy = delimiter
    return legacy or ","


def read_parameters(path: Path, max_bytes: int) -> dict[str, list[str]]:
    with path.open("rb") as source:
        data = source.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ParseLimitError("Die Parameter-CSV ist zu groß.")
    try:
        content = data.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError("Die Parameter-CSV muss UTF-8-kodiert sein.") from error

    source = io.StringIO(content, newline="")
    delimiter = parameter_delimiter(source)
    source.seek(0)
    reader = csv.reader(source, delimiter=delimiter, strict=True)
    columns = None
    parameters: dict[str, list[str]] = {}
    while True:
        line = reader.line_num + 1
        try:
            row = next(reader)
        except StopIteration:
            break
        except csv.Error as error:
            raise ValueError(f"Zeile {line} der Parameter-CSV ist ungültig.") from error
        if not row:
            continue
        if columns is None:
            columns = 2 if len(row) == 2 and "/" in row[0] else 3
        if len(row) != columns:
            count = "drei" if columns == 3 else "zwei"
            raise ValueError(f"Zeile {line} der Parameter-CSV muss {count} Spalten haben.")
        if columns == 3:
            table, field, value = row
            if not table.strip() or not field.strip():
                raise ValueError(
                    f"Zeile {line} der Parameter-CSV benötigt Tabellenname und Feldbezeichnung."
                )
            key = f"{table.strip()}/{field.strip()}"
        else:
            key, value = row
            if "/" not in key.strip()[1:-1]:
                raise ValueError(
                    f"Zeile {line} der Parameter-CSV benötigt einen Schlüssel im Format "
                    "Tabellenname/Wertebezeichnung."
                )
        parameters.setdefault(key, []).append(value)

    # Nur durchgehend gleiche Vorgaben gelten für alle Vorkommen.
    for targets in parameters.values():
        if len(targets) > 1 and targets.count(targets[0]) == len(targets):
            del targets[1:]
    return parameters


def matching_review_filename(path: Path, comparison_id: str, row_count: int) -> str | None:
    if not path.is_file():
        return None
    max_bytes = 1024 + row_count * (256 * 6 + 256)
    try:
        with path.open("rb") as source:
            data = source.read(max_bytes + 1)
        if len(data) > max_bytes:
            return None
        review = json.loads(data)
    except (OSError, ValueError, RecursionError):
        return None
    if (
        isinstance(review, dict)
        and type(review.get("version")) is int
        and review["version"] == 1
        and review.get("comparisonId") == comparison_id
        and isinstance(review.get("notes"), list)
    ):
        return path.name
    return None


def build_report_html(
    input_files: list[Path],
    table_marker: str,
    limits: ParseLimits | None = None,
    *,
    max_report_chars: int = MAX_REPORT_CHARS,
    parameter_file: Path | None = None,
    review_file: Path | None = None,
) -> str:
    has_parameters = parameter_file is not None
    parameters = (
        read_parameters(parameter_file, (limits or DESKTOP_PARSE_LIMITS).max_file_bytes)
        if parameter_file is not None else {}
    )
    matched: Counter[str] = Counter()
    parsed_files = [
        parse_codeplug_tables(path, table_marker, limits) for path in input_files
    ]
    table_titles = ordered_union(parsed_files)
    comparison_id = review_id(
        [{title: review_rows(table.rows) for title, table in tables.items()} for tables in parsed_files]
    )
    anchors = {
        title: make_anchor(title, index)
        for index, title in enumerate(table_titles, start=1)
    }
    total_rows = sum(
        len(parsed_file[title].rows)
        for parsed_file in parsed_files
        for title in parsed_file
    )
    review_filename = (
        matching_review_filename(review_file, comparison_id, total_rows)
        if review_file is not None else None
    )
    report_parts = ReportParts([
        "<!doctype html>",
        "<html lang='de'>",
        "<head>",
        "<meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",
        "<title>Codeplug Vergleich</title>",
        "<style>",
        REPORT_CSS,
        "</style>",
        "<script>" + REPORT_JS + "</script>",
        "</head>",
        "<body>",
        "<div id='top'></div>",
        "<header class='ui5-shellbar'>",
        "<span class='ui5-product-switch' aria-hidden='true'>&#9638;</span>",
        f"<span class='ui5-shell-title'>{html.escape(APP_NAME)}</span>",
        "<span class='ui5-shell-subtitle'>Codeplug Vergleichsreport</span>",
        "</header>",
        "<main class='ui5-page'>",
        "<section class='ui5-object-page-header'>",
        "<div class='ui5-title-row'>",
        "<div>",
        "<h1>Codeplug Vergleich</h1>",
        "<p class='ui5-subtitle'>HTML-Vergleichsreport im UI5/Fiori-Stil</p>",
        "</div>",
        "<div class='ui5-toolbar' aria-label='Tabellenaktionen'>",
        "<button class='ui5-button' type='button' data-action='open-all'>Alle Tabellen aufklappen</button>",
        "<button class='ui5-button' type='button' data-action='close-all'>Alle Tabellen zuklappen</button>",
        "<div class='global-filters' role='group' aria-label='Statusfilter für alle Tabellen'>",
        "<span class='global-filter-title'>Tabellenfilter:</span>",
        "<button type='button' class='summary-label summary-label-same global-filter-button' data-status='same' aria-pressed='false'>Übereinstimmungen</button>",
        "<button type='button' class='summary-label summary-label-different global-filter-button' data-status='different' aria-pressed='false'>Abweichungen</button>",
        "<button type='button' class='summary-label summary-label-missing global-filter-button' data-status='missing' aria-pressed='false'>Fehlende</button>",
        "<button type='button' class='summary-label summary-label-diff global-filter-button' data-status='diff' aria-pressed='false'>Diff</button>",
        (
            "<button id='parameter-filter' type='button' class='summary-label summary-label-diff' "
            "aria-pressed='false'>Parameter</button>"
            if has_parameters else ""
        ),
        "<label class='review-filter-label'>Prüfstatus <select id='review-filter'>",
        "<option value='all'>Geprüfte und ungeprüfte</option>",
        "<option value='checked'>Nur geprüfte</option>",
        "<option value='pending'>Nur ungeprüfte</option>",
        "</select></label>",
        "<label class='ui5-checkbox'><input id='hide-empty-tables' type='checkbox'>"
        "Tabellen ohne sichtbare Wertezeilen ausblenden</label>",
        "</div>",
        "<button class='ui5-button' type='button' data-action='export-pdf'>Als PDF exportieren</button>",
        "<button class='ui5-button' type='button' data-action='export-csv'>Als CSV exportieren</button>",
        "<div class='export-filters' role='group' aria-label='Statusfilter für den Export'>",
        "<span class='export-filter-title'>Exportfilter:</span>",
        "<label class='ui5-checkbox'><input class='export-status-filter' type='checkbox' value='same' checked>Übereinstimmungen</label>",
        "<label class='ui5-checkbox'><input class='export-status-filter' type='checkbox' value='different' checked>Abweichungen</label>",
        "<label class='ui5-checkbox'><input class='export-status-filter' type='checkbox' value='missing' checked>Fehlende</label>",
        "<label class='ui5-checkbox'><input class='export-status-filter' type='checkbox' value='diff'>Diff</label>",
        "</div>",
        "<label class='ui5-checkbox'><input id='export-visible-only' type='checkbox'>Tabellenfilter zusätzlich übernehmen</label>",
        "</div>",
        "</div>",
        f"<div id='review-toolbar' class='ui5-toolbar' data-comparison-id='{comparison_id}'>",
        "<button id='review-export' class='ui5-button' type='button'>Prüfvermerke exportieren</button>",
        "<button id='review-import' class='ui5-button' type='button'>Prüfvermerke importieren</button>",
        (
            f"<span>Passende Prüfvermerk-Datei gefunden. Wähle "
            f"<strong>{html.escape(review_filename)}</strong> beim Import aus.</span>"
            if review_filename is not None else ""
        ),
        "<input id='review-file' type='file' accept='.json,application/json' hidden>",
        "</div>",
        "<p id='review-status' role='status'></p>",
        "<p id='review-unsaved' role='status' hidden>"
        "Nicht exportierte Prüfvermerke. Bitte vor dem Schließen exportieren.</p>",
        "<div class='ui5-kpis'>",
        f"<div class='ui5-kpi'><span class='ui5-kpi-value'>{len(input_files)}</span><span class='ui5-kpi-label'>Dateien</span></div>",
        f"<div class='ui5-kpi'><span class='ui5-kpi-value'>{len(table_titles)}</span><span class='ui5-kpi-label'>Tabellen</span></div>",
        f"<div class='ui5-kpi'><span class='ui5-kpi-value'>{total_rows}</span><span class='ui5-kpi-label'>Werte</span></div>",
        "</div>",
        "</section>",
        "<section class='ui5-section ui5-panel'>",
        "<div class='ui5-panel-header'><span class='ui5-panel-title'>Vergleichsparameter</span></div>",
        "<div class='ui5-meta-grid'>",
        "<div>",
        "<div class='ui5-label'>Tabellen-Suchbegriff</div>",
        f"<div class='ui5-token-list'><span class='ui5-token'>{html.escape(table_marker)}</span></div>",
        "</div>",
        "<div>",
        "<div class='ui5-label'>Eingabedateien</div>",
        "<div class='ui5-token-list'>",
    ], max_report_chars)

    for path in input_files:
        report_parts.append(
            f"<span class='ui5-token input-file-token' "
            f"data-file-name='{html.escape(path.name, quote=True)}'>"
            f"{html.escape(path.name)}</span>"
        )
    report_parts.append("</div>")
    report_parts.append("</div>")
    report_parts.append("</div>")
    report_parts.append("</section>")
    report_parts.append("<section class='ui5-section ui5-panel toc-panel'>")
    report_parts.append("<details class='toc-details'>")
    report_parts.append("<summary>Inhaltsverzeichnis</summary>")
    report_parts.append("<div class='toc-search'>")
    report_parts.append(
        "<input id='toc-search' class='ui5-input' type='search' placeholder='Tabellen suchen' "
        "aria-label='Inhaltsverzeichnis durchsuchen'>"
    )
    report_parts.append(
        "<button class='ui5-button' type='button' data-action='clear-toc-search'>Suche leeren</button>"
    )
    report_parts.append(
        "<button class='ui5-button' type='button' data-toc-open='true'>Alle Zweige aufklappen</button>"
        "<button class='ui5-button' type='button' data-toc-open='false'>Alle Zweige zuklappen</button>"
    )
    report_parts.append("</div>")
    report_parts.append(
        "<p id='toc-empty' class='toc-empty'>Keine passende Tabelle gefunden.</p>"
    )
    render_toc(report_parts, anchors)
    report_parts.append("</details>")
    report_parts.append("</section>")
    report_parts.append(
        "<p id='no-visible-tables' role='status' hidden>"
        "Keine Wertezeilen für die aktuelle Filterauswahl.</p>"
    )

    for title in table_titles:
        anchor = html.escape(anchors[title], quote=True)
        per_file_rows = [
            parsed_file[title].rows if title in parsed_file else OrderedDict()
            for parsed_file in parsed_files
        ]
        keys = ordered_union(per_file_rows)
        counts = status_counts(per_file_rows)
        report_parts.append(f"<details class='codeplug-table ui5-panel' id='{anchor}'>")
        report_parts.append(
            f"<summary><span class='summary-title'>{html.escape(title)}</span>"
            f"{render_summary_metrics(anchor, counts)}"
            "<a class='top-link' href='#top'>Nach oben</a></summary>"
        )
        report_parts.append("<div class='table-wrap'>")
        report_parts.append("<table>")
        report_parts.append("<thead><tr><th>Key</th>")
        for path in input_files:
            report_parts.append(f"<th>{html.escape(path.name)}</th>")
        if has_parameters:
            report_parts.append("<th scope='col'>Parameter-Prüfung</th>")
        report_parts.append("<th scope='col'>Prüfvermerk</th></tr></thead><tbody>")
        if not keys:
            report_parts.append(
                render_row(
                    "Tabelle fehlt oder leer", [None] * len(input_files), "missing",
                    show_parameters=has_parameters,
                )
            )
        else:
            frequencies = Counter(field for field, _ in keys)
            for key, number in keys:
                values = [rows.get((key, number)) for rows in per_file_rows]
                parameter_key = f"{title}/{key}"
                if parameters and parameter_key not in parameters and title.startswith(table_marker):
                    parameter_key = f"{title.removeprefix(table_marker).strip()}/{key}"
                targets = parameters.get(parameter_key, [])
                position = 1 if len(targets) == 1 else number
                expected = None
                if position <= len(targets):
                    expected = targets[position - 1]
                    matched[parameter_key] = position
                label = f"{key} [{number}]" if frequencies[key] > 1 else key
                identity = [title, key] if number == 1 else [title, key, number]
                report_parts.append(render_row(
                    label, values, row_status(values), review_id(identity),
                    expected=expected, show_parameters=has_parameters,
                ))

        report_parts.append("</tbody></table>")
        report_parts.append("</div>")
        report_parts.append("</details>")

    unmatched = sum(len(targets) - matched[key] for key, targets in parameters.items())
    if unmatched:
        report_parts.append(
            "<details class='ui5-section ui5-panel' open>"
            f"<summary>CSV-Schlüssel ohne Treffer ({unmatched})</summary><ul>"
        )
        for key, targets in parameters.items():
            for number in range(matched[key] + 1, len(targets) + 1):
                label = f"{key} [{number}]" if len(targets) > 1 else key
                report_parts.append(f"<li>{html.escape(label)}</li>")
        report_parts.append("</ul></details>")
    report_parts.extend(["</main>", "</body>", "</html>"])
    return report_parts.render()


def build_report(
    input_files: list[Path],
    output_file: Path,
    table_marker: str,
    limits: ParseLimits | None = None,
    *,
    parameter_file: Path | None = None,
) -> None:
    source_files = input_files if parameter_file is None else [*input_files, parameter_file]
    for path in source_files:
        if output_file.resolve() == path.resolve() or (
            output_file.exists() and output_file.samefile(path)
        ):
            raise ValueError("Die Ausgabedatei darf keine Eingabedatei überschreiben.")

    if limits is None:
        input_mib = desktop_limit(
            "TABLEDIFF_MAX_INPUT_MIB",
            DESKTOP_PARSE_LIMITS.max_file_bytes // MIB,
            (sys.maxsize - 1) // MIB,
        )
        limits = replace(DESKTOP_PARSE_LIMITS, max_file_bytes=input_mib * MIB)
    report_chars = desktop_limit("TABLEDIFF_MAX_REPORT_CHARS", MAX_REPORT_CHARS)
    review_file = output_file.with_suffix(".json")
    report = build_report_html(
        input_files, table_marker, limits, max_report_chars=report_chars,
        parameter_file=parameter_file,
        review_file=review_file if review_file != output_file else None,
    )
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=output_file.parent, delete=False
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(report)
        temporary_path.replace(output_file)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def render_summary_metrics(anchor: str, counts: Counter[str]) -> str:
    escaped_anchor = html.escape(anchor, quote=True)
    diff_count = counts["different"] + counts["missing"]
    return (
        "<span class='summary-metrics'>"
        f"<button type='button' class='summary-label summary-label-same' data-status='same' aria-pressed='false' "
        f"data-table-id='{escaped_anchor}'>"
        f"{counts['same']} Übereinstimmungen</button>"
        f"<button type='button' class='summary-label summary-label-different' data-status='different' aria-pressed='false' "
        f"data-table-id='{escaped_anchor}'>"
        f"{counts['different']} Abweichungen</button>"
        f"<button type='button' class='summary-label summary-label-missing' data-status='missing' aria-pressed='false' "
        f"data-table-id='{escaped_anchor}'>"
        f"{counts['missing']} Fehlende</button>"
        f"<button type='button' class='summary-label summary-label-diff' data-status='diff' aria-pressed='false' "
        f"data-table-id='{escaped_anchor}'>"
        f"{diff_count} Diff</button>"
        "</span>"
    )


def render_row(
    key: str,
    values: list[str | None],
    status: str,
    row_id: str | None = None,
    *,
    expected: str | None = None,
    show_parameters: bool = False,
) -> str:
    review_attribute = f" data-review-id='{row_id}'" if row_id else ""
    parameter_attribute = " data-parameter='true'" if expected is not None else ""
    cells = [
        f"<tr data-status='{html.escape(status, quote=True)}'{review_attribute}{parameter_attribute}>"
        f"<td>{html.escape(key)}</td>"
    ]
    for value in values:
        css_class = value_class(values, value)
        title = ""
        if expected is not None and value != expected:
            css_class += " parameter-mismatch"
            reason = "Wert fehlt" if value is None else "Weicht vom Sollwert ab"
            title = f" title='{reason}'"
        display_value = "" if value is None else value
        if display_value == "":
            cells.append(f"<td class='{css_class} empty'{title}>&nbsp;</td>")
        else:
            cells.append(f"<td class='{css_class}'{title}>{html.escape(display_value)}</td>")
    if show_parameters:
        if expected is None:
            cells.append("<td class='parameter-cell'></td>")
        else:
            matches = all(value == expected for value in values)
            state = "match" if matches else "mismatch"
            label = "stimmt überein" if matches else "Abweichung"
            target = f"<code>{html.escape(expected)}</code>" if expected else "(leer)"
            cells.append(
                "<td class='parameter-cell'>"
                f"<span class='parameter-badge parameter-{state}'>Parameter · {label}</span>"
                f"<div>Sollwert: {target}</div></td>"
            )
    if row_id:
        label = html.escape(key, quote=True)
        cells.append(
            "<td class='review-cell'><div class='review-fields'>"
            f"<textarea class='ui5-input review-comment' rows='1' maxlength='256' "
            f"aria-label='Kommentar zu {label}' placeholder='Kommentar'></textarea>"
            f"<label><input type='checkbox' class='review-checked' "
            f"aria-label='Geprüft: {label}'> Geprüft</label></div></td>"
        )
    else:
        cells.append("<td class='review-cell'></td>")
    cells.append("</tr>")
    return "".join(cells)
