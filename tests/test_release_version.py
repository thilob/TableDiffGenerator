# SPDX-License-Identifier: GPL-3.0-or-later

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ReleaseVersionTest(unittest.TestCase):
    def test_check_and_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / "release_tools/release_version.py"
            script.parent.mkdir()
            script.write_bytes((Path(__file__).resolve().parents[1] / "release_tools/release_version.py").read_bytes())
            metadata = root / "tablediff/metadata.py"
            metadata.parent.mkdir()
            metadata.write_text('APP_VERSION = "2.3.4"\n')
            chart = root / "Kubernetes/helm/tablediffgenerator/Chart.yaml"
            chart.parent.mkdir(parents=True)
            original = 'apiVersion: v2\nversion: 1.0.0\nappVersion: "1.0.0"\n'
            chart.write_text(original)

            def run(*args):
                return subprocess.run(
                    [sys.executable, str(script), *args], capture_output=True, text=True
                )

            self.assertNotEqual(run().returncode, 0)
            self.assertEqual(chart.read_text(), original)
            self.assertEqual(run("--write").returncode, 0)
            self.assertEqual(chart.read_text(), original.replace("1.0.0", "2.3.4"))
            self.assertEqual(run("--expected", "2.3.4").stdout.strip(), "2.3.4")
            self.assertNotEqual(run("--expected", "1.0.0").returncode, 0)
            chart.write_text("version: 2.3.4\n")
            self.assertNotEqual(run("--write").returncode, 0)
