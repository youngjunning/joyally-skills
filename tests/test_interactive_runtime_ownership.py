from __future__ import annotations

import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / "skills/design/joyally-image"
CHARTS = ROOT / "skills/design/joyally-charts"
EXAMPLE = CHARTS / "runtime/diagram/examples/agent-tool-call.workflow.json"


class InteractiveRuntimeOwnershipTest(unittest.TestCase):
    def run_command(self, *args: object) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            list(map(str, args)),
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=45,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return result

    def test_runtime_belongs_to_charts_and_image_entry_only_forwards(self) -> None:
        self.assertTrue((CHARTS / "runtime/diagram/bin/archify.mjs").is_file())
        self.assertTrue((CHARTS / "scripts/joyally-diagram.mjs").is_file())
        self.assertFalse((IMAGE / "runtime/diagram").exists())
        self.assertTrue((IMAGE / "scripts/joyally-diagram.mjs").is_file())

    def test_charts_validates_with_its_bundled_palette_snapshot(self) -> None:
        snapshot = CHARTS / "runtime/diagram/assets/joyally-diagram.tokens.json"
        self.assertTrue(snapshot.is_file())
        result = self.run_command(
            "python3", CHARTS / "scripts/validate-diagram-theme.py"
        )
        self.assertIn("72 contrast pairs", result.stdout)


if __name__ == "__main__":
    unittest.main()
