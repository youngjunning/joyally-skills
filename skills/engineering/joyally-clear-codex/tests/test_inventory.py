import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).parents[1] / "scripts" / "inventory_codex.py"


def audit(home, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--codex-home", str(home), "--format", "json", *args],
        text=True, capture_output=True,
    )


class InventoryTests(unittest.TestCase):
    def test_preserves_private_entries_and_does_not_follow_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "codex"
            archive = home / "archived_sessions"
            archive.mkdir(parents=True)
            saved = archive / "private-session-name"
            saved.write_bytes(b"abcd")
            outside = Path(tmp) / "outside"
            outside.mkdir()
            (outside / "secret").write_bytes(b"x" * 99)
            (archive / "linked").symlink_to(outside)
            for directory in ("browser", "worktrees", "unrecognized-private-name"):
                (home / directory).mkdir()
                (home / directory / "private").write_bytes(b"token")
            result = audit(home)
            self.assertEqual(result.returncode, 0)
            rows = json.loads(result.stdout)["surfaces"]
            self.assertEqual(rows["history"]["regular_bytes"], 4)
            self.assertEqual(rows["history"]["links_skipped"], 1)
            for category in ("profiles", "worktrees", "unknown"):
                self.assertEqual(rows[category]["scope"], "top-level")
                self.assertEqual(rows[category]["visited"], 1)
            self.assertNotIn("private", result.stdout)
            # Validate the documented quarantine / recovery round trip on fixture data.
            quarantine = Path(tmp) / "held"
            saved.rename(quarantine)
            self.assertEqual(json.loads(audit(home).stdout)["surfaces"]["history"]["regular_bytes"], 0)
            quarantine.rename(saved)
            self.assertEqual(saved.read_bytes(), b"abcd")

    def test_limits_and_missing_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            cache = home / "cache"
            cache.mkdir()
            for n in range(8):
                (cache / str(n)).touch()
            row = json.loads(audit(home, "--entry-limit", "2").stdout)["surfaces"]["scratch"]
            self.assertTrue(row["partial"])
            self.assertEqual(row["visited"], 2)
            missing = audit(home / "missing")
            self.assertNotEqual(missing.returncode, 0)
            self.assertTrue(json.loads(missing.stdout)["root_partial"])
