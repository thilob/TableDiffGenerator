#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Erhält bisherige Skriptaufrufe und Importe über den alten Dateinamen.
# Einstieg: main aus tablediffgenerator.
# Weitergereichte Exporte: APP_NAME, APP_VERSION, DEFAULT_TABLE_MARKER,
#                          build_report, build_report_html, main.

"""Compatibility entry point for existing commands and imports."""

from tablediffgenerator import (
    APP_NAME,
    APP_VERSION,
    DEFAULT_TABLE_MARKER,
    __all__ as __all__,
    build_report,
    build_report_html,
    main,
)


if __name__ == "__main__":
    raise SystemExit(main())
