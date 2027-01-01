from pathlib import Path
import unittest


ROOT = Path(__file__).parents[1]


class CleanContractTests(unittest.TestCase):
    def test_unified_identity_and_routes(self):
        skill = (ROOT / "SKILL.md").read_text()
        prompt = (ROOT / "agents/openai.yaml").read_text()
        self.assertIn("name: joyally-clean", skill)
        self.assertIn("$joyally-clean", prompt)
        self.assertIn("## Codex 分支", skill)
        self.assertIn("## Mac 分支", skill)
        self.assertIn("references/hyperframes-artifacts.md", skill.split("## Mac 分支", 1)[1])
        self.assertNotIn("name: joyally-clear-codex", skill)
        self.assertNotIn("name: joyally-clear-mac", skill)

    def test_chrome_commands_are_discoverable(self):
        for name in ("SKILL.md", "agents/openai.yaml"):
            entry = (ROOT / name).read_text()
            for trigger in ("clean tab", "clean chrome"):
                self.assertIn(trigger, entry)
        self.assertIn("references/chrome-tabs.md", (ROOT / "SKILL.md").read_text())

    def test_branches_ship_their_resources(self):
        required = (
            "scripts/chrome-tabs.mjs",
            "references/chrome-tabs.md",
            "scripts/audit_codex.py",
            "scripts/inventory_codex.py",
            "scripts/find_app_residue.py",
            "scripts/inventory_skill_residue.py",
            "references/asset-cleanup.md",
            "references/cleanup-contract.md",
            "references/config-simplification.md",
            "references/cache-and-downloads.md",
            "references/uninstalled-apps.md",
            "references/retired-directories.md",
            "references/hyperframes-artifacts.md",
        )
        for relative in required:
            self.assertTrue((ROOT / relative).is_file(), relative)


if __name__ == "__main__":
    unittest.main()
