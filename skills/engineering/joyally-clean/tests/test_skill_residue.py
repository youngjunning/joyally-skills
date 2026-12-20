import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).parents[1] / "scripts" / "inventory_skill_residue.py"


class SkillResidueTests(unittest.TestCase):
    def inspect(self, repo, *args):
        result = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(repo), *args], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_inventory_preserves_registered_and_unregistered_active_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            category = repo / "skills" / "engineering"
            for name in ("registered", "broken", "active", "tracked", "retired"):
                (category / name).mkdir(parents=True)
            for name in ("registered", "active"):
                (category / name / "SKILL.md").write_text("entrypoint")
            (category / "tracked" / "old.txt").write_text("tracked work")
            subprocess.run(["git", "-C", str(repo), "add", "skills/engineering/tracked/old.txt"], check=True)
            retired = category / "retired"
            (retired / "node_modules").mkdir()
            (retired / "node_modules" / "dependency.js").write_text("dependency")
            (retired / "data").mkdir()
            (retired / "data" / "record.json").write_text("private-record-body")
            outside = Path(tmp) / "outside"
            outside.mkdir()
            (outside / "not-in-scope").write_text("external data")
            (retired / "linked").symlink_to(outside)
            (category / "installed-link").symlink_to(outside)
            (repo / "catalog.json").write_text(json.dumps([{"path": f"skills/engineering/{name}"} for name in ("registered", "broken", "missing")]))

            actual = self.inspect(repo)
            rows = {Path(item["path"]).name: item for item in actual["unregistered_directories"]}
            self.assertEqual(rows["active"]["state"], "unregistered_entrypoint")
            self.assertEqual(rows["tracked"]["state"], "unregistered_tracked")
            self.assertEqual(rows["retired"]["state"], "residue_candidate")
            self.assertIn("data/record.json", rows["retired"]["review_path_samples"])
            self.assertIn("node_modules", rows["retired"]["generated_name_samples_uninspected"])
            self.assertIn("linked", rows["retired"]["symlink_samples_not_followed"])
            self.assertIn("skills/engineering/installed-link", actual["uninspected_links_or_other_devices"])
            self.assertEqual(actual["registered_missing_entrypoints"], ["skills/engineering/broken"])
            self.assertEqual(actual["missing_registered_directories"], ["skills/engineering/missing"])
            self.assertTrue(actual["read_only"])
            self.assertNotIn("private-record-body", json.dumps(actual))
            self.assertNotIn("not-in-scope", json.dumps(actual))
            self.assertTrue((retired / "data" / "record.json").exists())
            limited = self.inspect(repo, "--max-entries", "1")
            self.assertTrue(next(item for item in limited["unregistered_directories"] if item["path"].endswith("retired"))["scan_bounded"])

    def test_invalid_catalog_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            (repo / "skills").mkdir()
            (repo / "catalog.json").write_text('[{"path":"skills/../outside"}]')
            result = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(repo)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("expected catalog paths", result.stderr)


if __name__ == "__main__":
    unittest.main()
