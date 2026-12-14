# SPDX-License-Identifier: GPL-3.0-or-later
# Liest HTML-Tabellen, ordnet Felder zu und bewertet Wertunterschiede.
# Datenmodelle: ParseLimits, HtmlTable mit text, CodeplugTable mit RowKey.
# Grenzen: DEFAULT_PARSE_LIMITS, ParseLimitError.
# TableParser: __init__, _ensure_maximum, handle_starttag, handle_endtag,
#              handle_data.
# Einlesen: normalize_text, read_text, parse_tables, parse_codeplug_tables.
# Zuordnung nach Vorkommen: extract_key_value_rows, ordered_union, make_anchor.
# Vergleich: value_class, row_status, status_counts.

from __future__ import annotations

import re
from collections import Counter, OrderedDict
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable, Iterator, TypeVar

RowKey = tuple[str, int]
Key = TypeVar("Key")


@dataclass(frozen=True)
class ParseLimits:
    max_file_bytes: int
    max_tables: int
    max_rows_per_table: int
    max_cells_per_table: int
    max_cell_chars: int


DEFAULT_PARSE_LIMITS = ParseLimits(
    max_file_bytes=72 * 1024 * 1024,
    max_tables=25560,
    max_rows_per_table=150000,
    max_cells_per_table=300000,
    max_cell_chars=12288,
)


class ParseLimitError(ValueError):
    pass


@dataclass
class HtmlTable:
    rows: list[list[str]]

    @property
    def text(self) -> str:
        return " ".join(cell for row in self.rows for cell in row)


@dataclass
class CodeplugTable:
    title: str
    rows: OrderedDict[RowKey, str]


class TableParser(HTMLParser):
    def __init__(self, limits: ParseLimits | None = None) -> None:
        super().__init__(convert_charrefs=True)
        self.limits = limits
        self.tables: list[HtmlTable] = []
        self._table_depth = 0
        self._rows: list[list[str]] = []
        self._current_row: list[str] | None = None
        self._current_cell_parts: list[str] | None = None
        self._cells_in_current_table = 0
        self._current_cell_chars = 0

    def _ensure_maximum(self, value: int, maximum: int, message: str) -> None:
        if value > maximum:
            raise ParseLimitError(message)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag == "table":
            self._table_depth += 1
            if self._table_depth == 1:
                self._rows = []
                self._cells_in_current_table = 0
        elif self._table_depth == 1 and tag == "tr":
            self._current_row = []
        elif self._table_depth == 1 and tag in {"td", "th"}:
            self._current_cell_parts = []
            self._current_cell_chars = 0

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if (
            tag in {"td", "th"}
            and self._table_depth == 1
            and self._current_cell_parts is not None
        ):
            if self._current_row is not None:
                self._cells_in_current_table += 1
                if self.limits is not None:
                    self._ensure_maximum(
                        self._cells_in_current_table,
                        self.limits.max_cells_per_table,
                        "Eine Tabelle enthaelt zu viele Zellen.",
                    )
                self._current_row.append(
                    normalize_text("".join(self._current_cell_parts))
                )
            self._current_cell_parts = None
        elif tag == "tr" and self._table_depth == 1 and self._current_row is not None:
            if self._current_row:
                self._rows.append(self._current_row)
                if self.limits is not None:
                    self._ensure_maximum(
                        len(self._rows),
                        self.limits.max_rows_per_table,
                        "Eine Tabelle enthaelt zu viele Zeilen.",
                    )
            self._current_row = None
        elif tag == "table" and self._table_depth > 0:
            if self._table_depth == 1:
                self.tables.append(HtmlTable(self._rows))
                if self.limits is not None:
                    self._ensure_maximum(
                        len(self.tables),
                        self.limits.max_tables,
                        "Die Eingabedatei enthaelt zu viele Tabellen.",
                    )
                self._rows = []
            self._table_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._table_depth == 1 and self._current_cell_parts is not None:
            self._current_cell_chars += len(data)
            if self.limits is not None:
                self._ensure_maximum(
                    self._current_cell_chars,
                    self.limits.max_cell_chars,
                    "Eine Tabellenzelle ist zu gross.",
                )
            self._current_cell_parts.append(data)


def normalize_text(value: str) -> str:
    return " ".join(value.replace("\xa0", " ").split())


def read_text(path: Path, limits: ParseLimits | None = None) -> str:
    if limits is None:
        data = path.read_bytes()
    else:
        with path.open("rb") as source:
            data = source.read(limits.max_file_bytes + 1)
        if len(data) > limits.max_file_bytes:
            raise ParseLimitError("Die Eingabedatei ist zu gross.")
    for encoding in ("utf-8-sig", "utf-16", "cp1252", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            pass
    return data.decode("utf-8", errors="replace")


def parse_tables(
    path: Path, limits: ParseLimits | None = None
) -> list[HtmlTable]:
    parser = TableParser(limits)
    parser.feed(read_text(path, limits))
    parser.close()
    return parser.tables


def parse_codeplug_tables(
    path: Path,
    table_marker: str,
    limits: ParseLimits | None = None,
) -> OrderedDict[str, CodeplugTable]:
    html_tables = parse_tables(path, limits)
    result: OrderedDict[str, CodeplugTable] = OrderedDict()
    occurrences: Counter[tuple[str, str]] = Counter()

    index = 0
    while index < len(html_tables):
        table = html_tables[index]
        title = normalize_text(table.text)
        if table_marker in title:
            if title not in result:
                result[title] = CodeplugTable(title=title, rows=OrderedDict())
            data = html_tables[index + 1] if index + 1 < len(html_tables) else None
            for field, value in extract_key_value_rows(data):
                occurrences[title, field] += 1
                result[title].rows[field, occurrences[title, field]] = value
            index += 2
        else:
            index += 1

    return result


def extract_key_value_rows(table: HtmlTable | None) -> Iterator[tuple[str, str]]:
    if table is None:
        return

    for row in table.rows:
        if len(row) < 3:
            continue
        key = normalize_text(row[1])
        value = normalize_text(row[2])
        if not key or key.lower() == "field":
            continue
        yield key, value


def ordered_union(groups: Iterable[Iterable[Key]]) -> list[Key]:
    seen: OrderedDict[Key, None] = OrderedDict()
    for group in groups:
        for key in group:
            seen.setdefault(key, None)
    return list(seen)


def value_class(values: list[str | None], current: str | None) -> str:
    if current is None:
        return "missing"

    present_values = [value for value in values if value is not None]
    if len(present_values) == len(values) and len(set(present_values)) == 1:
        return "same"

    counts = Counter(present_values)
    most_common_count = max(counts.values(), default=0)
    if (
        counts[current] == most_common_count
        and list(counts.values()).count(most_common_count) == 1
    ):
        return "same"

    return "different"


def row_status(values: list[str | None]) -> str:
    if any(value is None for value in values):
        return "missing"

    if len(set(values)) == 1:
        return "same"

    return "different"


def status_counts(rows_per_file: list[OrderedDict[RowKey, str]]) -> Counter[str]:
    counts: Counter[str] = Counter()
    keys = ordered_union(rows_per_file)
    if not keys:
        counts["missing"] = 1
        return counts

    for key in keys:
        values = [rows.get(key) if key in rows else None for rows in rows_per_file]
        counts[row_status(values)] += 1
    return counts


def make_anchor(title: str, index: int) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", title).strip("-").lower()
    return f"table-{index}-{slug or 'codeplug'}"
