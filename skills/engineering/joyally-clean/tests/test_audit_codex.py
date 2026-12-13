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
    def test_peaks_cover_full_log_and_large_outputs_use_serialized_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "session.jsonl"
            calls = [{"input_tokens": n, "cached_input_tokens": 0} for n in (1, 8, 6, 4, 1)]
            calls.append({"input_tokens": 99})
            events = [{"type": "token_usage_record", "payload": {"usage": call}} for call in calls]
            for length in (16382, 16383):
                events.append({"type": "response_item", "payload": {
                    "type": "custom_tool_call_output", "output": "a" * length}})
            log.write_text("\n".join(map(json.dumps, events)))
            stats = AUDIT.session_stats(log, detail_limit=1)
            peaks = stats["prompt_cache"]["uncached_peaks"]
            self.assertEqual([p["call"] for p in peaks["items"]], [2, 3, 4])
            self.assertEqual((peaks["measured_calls"], peaks["observed_uncached_tokens"], peaks["share"]),
                             (5, 20, 0.9))
            self.assertEqual(stats["tool_outputs"]["over_16kib"],
                             {"count": 1, "bytes": 16385, "byte_share": 0.5})
            log.write_text(json.dumps(events[5]))
            peaks = AUDIT.session_stats(log)["prompt_cache"]["uncached_peaks"]
            self.assertIsNone(peaks["observed_uncached_tokens"])
            self.assertIsNone(peaks["share"])
            text = AUDIT.format_text(AUDIT.build_report(Path(tmp), Path(tmp), log))
            self.assertIn("observed uncached tokens=None, measured calls=0/1", text)
            log.write_text(json.dumps({"type": "token_usage_record", "payload": {
                "usage": {"input_tokens": 40, "cached_input_tokens": 40}}}) + "\n" + log.read_text())
            text = AUDIT.format_text(AUDIT.build_report(Path(tmp), Path(tmp), log))
            self.assertIn("observed uncached tokens=0, measured calls=1/2", text)
            self.assertIn("partial cache coverage", text)

    def test_default_disk_budget_and_deferred_tree_scans(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            for n in range(3):
                (home / str(n)).touch()
            self.assertTrue(AUDIT.tree_stats(home, limit=2)["partial"])
            report = AUDIT.build_report(home, home, None, skip_tree_sizes=True)
            self.assertIsNone(report["plugins"]["cache"])
            self.assertIsNone(report["memory"]["tree"])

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
                                    "<skills_instructions>skill</skills_instructions>\n"
                                    "# AGENTS.md instructions for repo\n"
                                    "<INSTRUCTIONS>private rule</INSTRUCTIONS>"
                                )
                            }
                        ],
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "developer",
                        "content": [{"text": "# AGENTS.md instructions for truncated\nprivate tail"}],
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
            self.assertEqual(report["session"]["usage"]["turns"], 1)
            self.assertEqual(report["session"]["source"], "session-jsonl")
            self.assertEqual(
                report["session"]["agents_prompt_bytes"],
                len((
                    "# AGENTS.md instructions for repo\n"
                    "<INSTRUCTIONS>private rule</INSTRUCTIONS>"
                ).encode("utf-8")),
            )
            self.assertGreater(report["session"]["initial_message_bytes_by_role"]["developer"], 0)
            self.assertEqual(report["session"]["tool_outputs"]["count"], 1)
            self.assertGreater(report["session"]["tool_outputs"]["bytes"], 0)
            self.assertEqual(report["session"]["tool_outputs"]["largest"][0]["ordinal"], 4)
            self.assertNotIn("secret-hash", json.dumps(report))
            self.assertNotIn("private tool body", json.dumps(report))
            self.assertNotIn("private rule", json.dumps(report))
            self.assertNotIn("private tail", json.dumps(report))
            self.assertNotIn(str(root), json.dumps(report))

    def test_reports_timeline_cache_compaction_tools_subagents_and_attachments(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            codex_home = root / "codex"
            agents_home = root / "agents"
            codex_home.mkdir()
            (agents_home / "skills").mkdir(parents=True)
            session = root / "rollout-2026-12-12-private-session-id.jsonl"
            rows = [
                {
                    "type": "session_meta",
                    "payload": {"context_window": 200, "id": "private-session-id"},
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "additional_tools",
                        "tools": [
                            {
                                "type": "namespace",
                                "name": "functions",
                                "description": "tools",
                                "tools": [
                                    {"name": "exec", "description": "run"},
                                    {"name": "wait", "description": "wait"},
                                ],
                            },
                            {
                                "type": "namespace",
                                "name": "mcp__demo",
                                "description": "demo",
                                "tools": [{"name": "search", "description": "search"}],
                            },
                        ],
                    },
                },
                {
                    "type": "turn_context",
                    "payload": {
                        "turn_id": "private-turn-1",
                        "model": "test-model",
                        "effort": "high",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "user",
                        "content": [
                            {"type": "input_text", "text": "private user text"},
                            {"type": "input_image", "image_url": "private-image"},
                            {"type": "input_image", "image_url": "private-image"},
                        ],
                    },
                },
                {
                    "ordinal": 5,
                    "type": "token_usage_record",
                    "payload": {
                        "turn_id": "private-turn-1",
                        "model": "test-model",
                        "usage": {
                            "input_tokens": 100,
                            "cached_input_tokens": 40,
                            "output_tokens": 10,
                            "reasoning_output_tokens": 3,
                            "total_tokens": 110,
                        },
                        "turn_token_usage": {
                            "input_tokens": 100,
                            "cached_input_tokens": 40,
                            "output_tokens": 10,
                            "reasoning_output_tokens": 3,
                            "total_tokens": 110,
                        },
                        "thread_token_usage": {
                            "input_tokens": 100,
                            "cached_input_tokens": 40,
                            "output_tokens": 10,
                            "reasoning_output_tokens": 3,
                            "total_tokens": 110,
                        },
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "additional_tools",
                        "tools": [
                            {
                                "type": "namespace",
                                "name": "mcp__late",
                                "description": "late tools",
                                "tools": [
                                    {"name": "late_search", "description": "search"}
                                ],
                            }
                        ],
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call",
                        "name": "late_search",
                        "call_id": "private-call-late",
                        "arguments": "private late query",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call_output",
                        "call_id": "private-call-late",
                        "output": "private late result",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call",
                        "namespace": "collaboration",
                        "name": "spawn_agent",
                        "call_id": "private-call-1",
                        "arguments": "private child prompt",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call_output",
                        "call_id": "private-call-1",
                        "output": "private child result",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "custom_tool_call",
                        "name": "exec",
                        "call_id": "private-call-2",
                        "input": "await tools.exec_command({cmd: 'private command'})",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "custom_tool_call_output",
                        "call_id": "private-call-2",
                        "output": [{"type": "text", "text": "private output one"}],
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "custom_tool_call",
                        "name": "exec",
                        "call_id": "private-call-3",
                        "input": "await tools.exec_command({cmd: 'private command'})",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "custom_tool_call_output",
                        "call_id": "private-call-3",
                        "output": [{"type": "text", "text": "private output two"}],
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call",
                        "name": "wait",
                        "call_id": "private-call-4",
                        "arguments": "{}",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call_output",
                        "call_id": "private-call-4",
                        "output": "private wait output",
                    },
                },
                {
                    "ordinal": 14,
                    "type": "token_usage_record",
                    "payload": {
                        "turn_id": "private-turn-1",
                        "model": "test-model",
                        "usage": {
                            "input_tokens": 180,
                            "cached_input_tokens": 20,
                            "output_tokens": 20,
                            "reasoning_output_tokens": 5,
                            "total_tokens": 200,
                        },
                        "turn_token_usage": {
                            "input_tokens": 280,
                            "cached_input_tokens": 60,
                            "output_tokens": 30,
                            "reasoning_output_tokens": 8,
                            "total_tokens": 310,
                        },
                        "thread_token_usage": {
                            "input_tokens": 280,
                            "cached_input_tokens": 60,
                            "output_tokens": 30,
                            "reasoning_output_tokens": 8,
                            "total_tokens": 310,
                        },
                    },
                },
                {
                    "ordinal": 15,
                    "type": "compacted",
                    "payload": {
                        "window_number": 2,
                        "replacement_history": [{"private": "history"}],
                        "replacement_history_metadata": [{"private": "metadata"}],
                        "retained_context": {"private": "summary"},
                        "latest_token_usage_record": {
                            "payload": {"turn_id": "private-turn-1"}
                        },
                    },
                },
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "item_completed",
                        "item": {"type": "SubAgentActivity"},
                    },
                },
                {"type": "inter_agent_communication_metadata", "payload": {}},
                {
                    "type": "turn_context",
                    "payload": {
                        "turn_id": "private-turn-2",
                        "model": "test-model",
                        "effort": "low",
                    },
                },
                {
                    "ordinal": 19,
                    "type": "token_usage_record",
                    "payload": {
                        "turn_id": "private-turn-2",
                        "model": "test-model",
                        "usage": {
                            "input_tokens": 80,
                            "cached_input_tokens": 64,
                            "output_tokens": 7,
                            "reasoning_output_tokens": 2,
                            "total_tokens": 87,
                        },
                        "turn_token_usage": {
                            "input_tokens": 80,
                            "cached_input_tokens": 64,
                            "output_tokens": 7,
                            "reasoning_output_tokens": 2,
                            "total_tokens": 87,
                        },
                        "thread_token_usage": {
                            "input_tokens": 360,
                            "cached_input_tokens": 124,
                            "output_tokens": 37,
                            "reasoning_output_tokens": 10,
                            "total_tokens": 397,
                        },
                    },
                },
            ]
            session.write_text("\n".join(json.dumps(row) for row in rows))

            report = AUDIT.session_stats(session, detail_limit=1)
            assert report is not None

            self.assertEqual(report["usage"]["model_calls"], 3)
            self.assertEqual(report["usage"]["turns"], 2)
            self.assertEqual(report["usage"]["timeline"]["total"], 3)
            self.assertEqual(report["usage"]["timeline"]["returned"], 1)
            self.assertTrue(report["usage"]["timeline"]["truncated"])
            self.assertEqual(report["turns"]["total"], 2)
            self.assertEqual(report["turns"]["returned"], 1)
            self.assertTrue(report["turns"]["truncated"])
            self.assertEqual(report["usage"]["thread_totals"]["input_tokens"], 360)
            self.assertEqual(report["usage"]["thread_totals"]["reasoning_output_tokens"], 10)
            self.assertEqual(report["context"]["window_tokens"], 200)
            self.assertEqual(report["context"]["peak_input_tokens"], 180)
            self.assertEqual(report["context"]["peak_utilization"], 0.9)
            self.assertEqual(report["prompt_cache"]["hit_ratio"], 0.3444)
            self.assertEqual(
                report["prompt_cache"]["material_hit_ratio_drops"]["total"], 1
            )
            self.assertEqual(report["compactions"]["count"], 1)
            self.assertGreater(
                report["compactions"]["totals"]["replacement_history_bytes"], 0
            )
            self.assertEqual(report["tool_definitions"]["sources"], 3)
            self.assertEqual(report["tool_definitions"]["events"], 3)
            self.assertEqual(report["tool_definitions"]["initial_events"], 2)
            self.assertEqual(report["tool_definitions"]["late_events"], 1)
            self.assertEqual(report["tool_definitions"]["tools"], 4)
            self.assertEqual(report["tool_calls"]["top_level"], 5)
            self.assertEqual(report["tool_calls"]["by_source"]["mcp__late"], 1)
            self.assertEqual(
                report["tool_calls"]["nested_references"]["by_tool"][
                    "exec_command"
                ],
                2,
            )
            self.assertEqual(report["tool_calls"]["poll_calls"], 1)
            self.assertEqual(report["tool_calls"]["poll_references"], 0)
            self.assertEqual(report["tool_calls"]["exact_repeat_extra_calls"], 1)
            self.assertEqual(
                report["tool_calls"]["exact_repeat_candidates"]["total"], 1
            )
            self.assertEqual(report["subagents"]["spawn_calls"], 1)
            self.assertEqual(report["subagents"]["activity_events"], 1)
            self.assertEqual(report["subagents"]["communication_events"], 1)
            self.assertFalse(report["subagents"]["inherited_context_bytes_available"])
            self.assertEqual(report["attachments"]["count"], 2)
            self.assertEqual(report["attachments"]["duplicate_blocks"], 1)
            serialized = json.dumps(report)
            for private_value in (
                "private-session-id",
                "private-turn-1",
                "private-call-1",
                "private child prompt",
                "private command",
                "private output one",
                "private late query",
                "private late result",
                "private-image",
                str(root),
            ):
                self.assertNotIn(private_value, serialized)


if __name__ == "__main__":
    unittest.main()
