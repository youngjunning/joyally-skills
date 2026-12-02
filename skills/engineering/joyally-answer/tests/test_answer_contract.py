from pathlib import Path
import re
import unittest


SKILL_DIR = Path(__file__).resolve().parents[1]
ROOT = SKILL_DIR.parents[2]


class AnswerContractTests(unittest.TestCase):
    def test_current_identity_is_consistent_at_every_entry(self):
        skill = (SKILL_DIR / "SKILL.md").read_text()
        prompt = (SKILL_DIR / "agents/openai.yaml").read_text()
        catalog = (ROOT / "catalog.json").read_text()
        self.assertEqual(SKILL_DIR.name, "joyally-answer")
        self.assertRegex(skill, r"(?m)^name: joyally-answer$")
        self.assertIn("$joyally-answer", prompt)
        self.assertIn('"path": "skills/engineering/joyally-answer"', catalog)
        for source in (SKILL_DIR / "SKILL.md", SKILL_DIR / "README.md", *(SKILL_DIR / "references").glob("*.md")):
            self.assertNotIn("joyally-final-answer", source.read_text(), source)

    def test_local_skill_links_resolve(self):
        for source in SKILL_DIR.rglob("*.md"):
            for link in re.findall(r"\[[^]]+\]\(([^)]+)\)", source.read_text()):
                if link.startswith(("https://", "http://", "mailto:")) or " " in link:
                    continue
                target = source.parent / link.split("#", 1)[0]
                self.assertTrue(target.is_file(), f"{source}: broken link {link}")

    def test_structured_example_keeps_decision_before_receipts(self):
        contract = (SKILL_DIR / "references/turn-report.md").read_text()
        example = contract.split("## Complete example", 1)[1].split("```markdown", 1)[1].split("```", 1)[0]
        markers = ["**摘要：**", "目录会随当前位置正确高亮", "激活区间单元测试", "**蒸馏：**", "使用技能：", "[owner/repository]"]
        offsets = [example.index(marker) for marker in markers]
        self.assertEqual(offsets, sorted(offsets))
        self.assertIn("Safari 上的效果还没有验证", example)


if __name__ == "__main__":
    unittest.main()
