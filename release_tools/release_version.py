# SPDX-License-Identifier: GPL-3.0-or-later
"""Synchronize Helm release metadata with the application version."""

import argparse
import re
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHART = ROOT / "Kubernetes/helm/tablediffgenerator/Chart.yaml"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update Chart.yaml")
    parser.add_argument("--expected", help="Verify a requested release version")
    args = parser.parse_args()
    version = runpy.run_path(str(ROOT / "tablediff/metadata.py"))["APP_VERSION"]
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        parser.error(f"Expected X.Y.Z for APP_VERSION, got {version!r}")
    if args.expected is not None and args.expected != version:
        parser.error(f"Requested {args.expected!r}, but APP_VERSION is {version}")

    original = CHART.read_text(encoding="utf-8")
    updated = original
    for key, value in (("version", version), ("appVersion", f'"{version}"')):
        updated, count = re.subn(
            rf"^{key}:.*$", f"{key}: {value}", updated, flags=re.MULTILINE
        )
        if count != 1:
            parser.error(f"Expected exactly one top-level {key} in {CHART}")
    if updated != original:
        if not args.write:
            parser.error("Stale Chart.yaml. Run python3 release_tools/release_version.py --write")
        CHART.write_text(updated, encoding="utf-8")
    print(version)


if __name__ == "__main__":
    main()
