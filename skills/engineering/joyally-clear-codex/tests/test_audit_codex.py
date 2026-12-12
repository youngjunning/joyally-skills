import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).parents[1] / "scripts" / "audit_codex.py"
SPEC = importlib.util.spec_from_file_location("audit_codex", SCRIPT)
AUDIT = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(AUDIT)


class AuditCodexTests(unittest.TestCase):
    def test_reports_config_skills_memory_and_session_without_config_values(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            codex_home = root / "codex"
            agents_home = root / "agents"
            codex_home.mkdir()
            (agents_home / "skills" / "kept-skill").mkdir(parents=True)
            (agents_home / "skills" / "kept-skill" / "SKILL.md").write_text(
                "---\nname: kept-skill\ndescription: test\n---\n"
            )
            (agents_home / "skills" / "broken-skill").symlink_to(root / "missing")
            memories = codex_home / "memories"
            memories.mkdir()
            (memories / "memory_summary.md").write_text("summary")
            (memories / "MEMORY.md").write_text("registry")
            (codex_home / "config.toml").write_text(
                """
[features]
memories = true
plugins = true

[plugins."browser@openai-bundled"]
enabled = false

[plugins."computer-use@openai-bundled"]
enabled = true

[hooks.state."sample@market:hooks/hooks.json:stop:0:0"]
trusted_hash = "secret-hash"

[memories]
generate_memories = true
use_memories = true

[[skills.config]]
path = "/tmp/disabled-skill/SKILL.md"
enabled = false
""".strip()
            )
            session = root / "session.jsonl"
            rows = [
                {
                    "type": "response_item",
                    "payload": {
                        "type": "additional_tools",
                        "tools": [{"name": "example", "description": "tool"}],
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "developer",
                        "content": [
                            {
                                "text": (
                                    "## Memory\nheader\n"
                                    "========= MEMORY_SUMMARY ENDS =========\n"
                                    "<skills_instructions>skill</skills_instructions>"
                                )
                            }
                        ],
                    },
                },
                {
                    "type": "token_usage_record",
                    "payload": {
                        "usage": {
                            "input_tokens": 100,
                            "cached_input_tokens": 40,
                        }
                    },
                },
                {
                    "ordinal": 4,
                    "type": "response_item",
                    "payload": {
                        "type": "custom_tool_call_output",
                        "output": [{"type": "text", "text": "private tool body"}],
                    },
                },
                {
                    "type": "token_usage_record",
                    "payload": {
                        "usage": {
                            "input_tokens": 150,
                            "cached_input_tokens": 120,
                        }
                    },
                },
            ]
            session.write_text("\n".join(json.dumps(row) for row in rows))

            report = AUDIT.build_report(codex_home, agents_home, session)

            self.assertEqual(report["skills"]["entries"], 2)
            self.assertEqual(report["skills"]["valid"], 1)
            self.assertEqual(report["skills"]["broken_symlinks"], ["broken-skill"])
            self.assertEqual(report["memory"]["summary_bytes"], 7)
            self.assertTrue(report["plugins"]["browser_bundle"]["computer-use@openai-bundled"])
            self.assertEqual(report["session"]["first_usage"]["input_tokens"], 100)
            self.assertEqual(report["session"]["last_usage"]["input_tokens"], 150)
            self.assertEqual(report["session"]["file"], "session.jsonl")
            self.assertEqual(report["session"]["tool_outputs"]["count"], 1)
            self.assertGreater(report["session"]["tool_outputs"]["bytes"], 0)
            self.assertEqual(report["session"]["tool_outputs"]["largest"][0]["ordinal"], 4)
            self.assertNotIn("secret-hash", json.dumps(report))
            self.assertNotIn("private tool body", json.dumps(report))
            self.assertNotIn(str(root), json.dumps(report))


if __name__ == "__main__":
    unittest.main()
