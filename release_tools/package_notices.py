# SPDX-License-Identifier: GPL-3.0-or-later
# Erstellt Lizenzhinweise und ein Verzeichnis gebündelter nativer Dateien.
# Quellen: python_notice und ubuntu_notices.
# Paketierung und CLI-Einstieg: package_notices.

"""Include the build interpreter's notices and list the bundled native files."""

import json
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path
from urllib.parse import quote

from PyInstaller.archive.readers import CArchiveReader


def python_notice() -> Path:
    base = Path(sys.base_prefix)
    candidates = [
        base / "LICENSE.txt",
        base / "LICENSE",
        base / "Lib" / "LICENSE.txt",
        Path(sysconfig.get_path("stdlib")) / "LICENSE.txt",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise SystemExit(f"Could not locate the license for the build interpreter at {base}.")


def ubuntu_notices(binary_manifest: Path, destination: Path) -> list[str]:
    sources = []
    packages = set()
    binaries = json.loads(binary_manifest.read_text(encoding="utf-8"))
    base = Path(sys.base_prefix).resolve()
    for name, source in binaries:
        path = Path(source).resolve()
        if path.is_relative_to(base):
            continue
        candidates = [str(path)]
        if str(path).startswith("/usr/lib/"):
            candidates.append(str(path).removeprefix("/usr"))
        for candidate in candidates:
            owner = subprocess.run(
                ["dpkg-query", "-S", candidate], capture_output=True, text=True
            )
            if owner.returncode == 0:
                packages.add(owner.stdout.split(": ", 1)[0].split(", ")[0])
                break
        else:
            raise SystemExit(f"No Ubuntu package found for bundled library {name}: {path}")

    for package in sorted(packages):
        name, source, version = subprocess.check_output(
            ["dpkg-query", "-W", "-f=${Package}\t${source:Package}\t${source:Version}", package],
            text=True,
        ).split("\t")
        notice = Path("/usr/share/doc") / name / "copyright"
        shutil.copyfile(notice, destination / f"{name}.copyright")
        sources.append(
            f"{name}: https://launchpad.net/ubuntu/+source/{source}/{quote(version, safe='')}"
        )
    return sources


def package_notices(executable: Path, destination: Path) -> None:
    destination.mkdir()
    shutil.copyfile(python_notice(), destination / "CPython-LICENSE.txt")
    archive = CArchiveReader(str(executable))
    binaries = sorted(name for name, entry in archive.toc.items() if entry[-1] == "b")
    version = ".".join(map(str, sys.version_info[:3]))
    sources = [
        f"CPython {version}: https://www.python.org/ftp/python/{version}/Python-{version}.tar.xz"
    ]
    if sys.platform == "linux":
        sources.extend(ubuntu_notices(
            executable.with_name("native-library-inputs.json"), destination
        ))
    elif sys.platform == "win32":
        shutil.copytree(
            Path(__file__).with_name("windows-notices"), destination, dirs_exist_ok=True
        )
        sources.append(
            f"CPython Windows dependency versions: https://github.com/python/cpython/blob/v{version}/PCbuild/get_externals.bat"
        )
    (destination / "CONTENTS.txt").write_text(
        "Bundled native files\n\n" + "\n".join(binaries)
        + "\n\nUpstream sources\n\n" + "\n".join(sources) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    package_notices(Path(sys.argv[1]), Path(sys.argv[2]))
