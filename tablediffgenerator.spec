# SPDX-License-Identifier: GPL-3.0-or-later
# Beschreibt die Erstellung des eigenständigen Desktop-Programms mit PyInstaller.
# Schritte: Analysis für tablediffgenerator.py, Windows-Filter is_windows_runtime,
#           PYZ für Python-Module, EXE für das ausführbare Paket.
# Linux: schreibt die Eingabeliste für die Lizenzprüfung nativer Bibliotheken.

import json
import sys
from pathlib import Path
from runpy import run_path

from PyInstaller.config import CONF

project_root = Path(globals().get("SPECPATH", Path.cwd())).resolve()

a = Analysis(
    ["tablediffgenerator.py"],
    pathex=[str(project_root)],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
if sys.platform == "win32":
    runtime = run_path(str(project_root / "release_tools" / "windows_runtime.py"))
    is_windows_runtime = runtime["is_windows_runtime"]
    a.binaries = [entry for entry in a.binaries if not is_windows_runtime(entry[0])]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    exclude_binaries=False,
    name="tablediffgenerator",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
)

if sys.platform == "linux":
    manifest = [(name, source) for name, source, kind in a.binaries if kind != "SYMLINK"]
    (Path(CONF["distpath"]) / "native-library-inputs.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
