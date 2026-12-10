import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "check_markdown_emphasis.py"
SPEC = importlib.util.spec_from_file_location("check_markdown_emphasis", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class MarkdownEmphasisTest(unittest.TestCase):
    def check(self, source: str) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "article.md"
            path.write_text(source, encoding="utf-8")
            return MODULE.findings(path)

    def test_rejects_sentence_punctuation_inside_strong_span(self):
        result = self.check("只认四个动作：**找人、打分。**公式接着解释。\n")
        self.assertEqual(len(result), 1)
        self.assertIn("move '。' after the closing **", result[0])

    def test_accepts_punctuation_after_strong_span(self):
        self.assertEqual(self.check("只认四个动作：**找人、打分**。公式接着解释。\n"), [])

    def test_ignores_code_examples(self):
        source = "`**行内示例。**`\n\n```md\n**围栏示例。**\n```\n"
        self.assertEqual(self.check(source), [])

    def test_shorter_or_annotated_fence_does_not_close_outer_fence(self):
        source = "````md\n**围栏示例。**\n```not-a-close\n**仍在围栏内。**\n````\n"
        self.assertEqual(self.check(source), [])

    def test_checks_sentence_end_too(self):
        result = self.check("**整句结论。**\n")
        self.assertEqual(len(result), 1)


if __name__ == "__main__":
    unittest.main()
