# SPDX-License-Identifier: GPL-3.0-or-later
# Erkennt Microsoft-Laufzeitdateien, die das Windows-Zielsystem bereitstellt.
# Funktion: is_windows_runtime filtert Dateinamen für die PyInstaller-Spec.
# Direktaufruf: prüft das fertige EXE-Archiv auf ausgeschlossene DLLs.

"""Keep Windows system runtime DLLs out of our distributable bundle."""

import sys
from pathlib import PureWindowsPath


def is_windows_runtime(name: str) -> bool:
    filename = PureWindowsPath(name).name.lower()
    return filename == "ucrtbase.dll" or (
        filename.endswith(".dll")
        and filename.startswith(("api-ms-win-", "vcruntime", "msvcp140", "concrt140"))
    )


if __name__ == "__main__":
    from PyInstaller.archive.readers import CArchiveReader

    bundled = sorted(
        name for name in CArchiveReader(sys.argv[1]).toc if is_windows_runtime(name)
    )
    if bundled:
        raise SystemExit("Microsoft runtime DLLs in bundle: " + ", ".join(bundled))
    print("Verified that the Windows bundle contains no Microsoft runtime DLLs.")
