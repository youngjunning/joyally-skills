from __future__ import annotations

import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / "skills/design/joyally-image"
CHARTS = ROOT / "skills/design/joyally-charts"
DIAGRAMS = ROOT / "skills/design/joyally-diagrams"
EXAMPLE = DIAGRAMS / "runtime/diagram/examples/agent-tool-call.workflow.json"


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

    def test_runtime_belongs_to_diagrams(self) -> None:
        self.assertTrue((DIAGRAMS / "runtime/diagram/bin/archify.mjs").is_file())
        self.assertTrue((DIAGRAMS / "references/mindmaps.md").is_file())
        self.assertTrue((CHARTS / "references/data-charts.md").is_file())
        for skill in (CHARTS, IMAGE):
            self.assertFalse((skill / "runtime/diagram/bin/archify.mjs").exists())
        for filename in ("joyally-diagram.mjs", "joyally-archify.mjs", "static_architecture_analysis.mjs"):
            self.assertFalse((IMAGE / "scripts" / filename).exists())

    def test_legacy_charts_entrypoints_match_the_new_entrypoint(self) -> None:
        args = ("validate", "workflow", EXAMPLE, "--json")
        canonical = self.run_command("node", DIAGRAMS / "scripts/joyally-diagram.mjs", *args)
        expected = json.loads(canonical.stdout)
        self.assertTrue(expected["ok"])
        for filename in ("joyally-diagram.mjs", "joyally-archify.mjs"):
            with self.subTest(filename=filename):
                result = self.run_command("node", CHARTS / "scripts" / filename, *args)
                self.assertEqual(json.loads(result.stdout), expected)
                self.assertIn("joyally-diagrams/scripts/joyally-diagram.mjs", result.stderr)

    def test_diagrams_validates_with_its_bundled_palette_snapshot(self) -> None:
        snapshot = DIAGRAMS / "runtime/diagram/assets/joyally-diagram.tokens.json"
        self.assertTrue(snapshot.is_file())
        result = self.run_command(
            "python3", DIAGRAMS / "scripts/validate-diagram-theme.py"
        )
        self.assertIn("72 contrast pairs", result.stdout)


if __name__ == "__main__":
    unittest.main()
