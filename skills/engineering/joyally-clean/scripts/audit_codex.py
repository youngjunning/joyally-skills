#!/usr/bin/env python3
"""Read-only audit of Codex context and local configuration overhead."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import tomllib
from typing import Any


BROWSER_PLUGINS = (
    "browser@openai-bundled",
    "chrome@openai-bundled",
    "computer-use@openai-bundled",
    "unified-computer-use@openai-bundled",
)

TOKEN_FIELDS = (
    "input_tokens",
    "cached_input_tokens",
    "cache_write_input_tokens",
    "output_tokens",
    "reasoning_output_tokens",
    "total_tokens",
)
COLLABORATION_TOOLS = {
    "followup_task",
    "interrupt_agent",
    "list_agents",
    "send_message",
    "spawn_agent",
    "wait_agent",
}
POLL_TOOLS = {"wait", "wait_agent", "write_stdin"}
NESTED_TOOL_PATTERN = re.compile(r"\btools\.([A-Za-z_][A-Za-z0-9_]*)\s*\(")
TEXT_BLOCK_TYPES = {"input_text", "output_text", "text"}
DEFAULT_DETAIL_LIMIT = 20


def tree_stats(path: Path, limit: int = 4000) -> dict[str, Any]:
    stats = {"bytes": 0, "files": 0, "partial": False}
    pending = [path]
    visited = 0
    if path.is_symlink():
        return {**stats, "partial": True}
    while pending:
        directory = pending.pop()
        try:
            entries = os.scandir(directory)
        except FileNotFoundError:
            stats["partial"] |= directory != path
            continue
        except OSError:
            stats["partial"] = True
            continue
        try:
            with entries:
                for item in entries:
                    if visited >= limit:
                        return {**stats, "partial": True}
                    visited += 1
                    if item.is_dir(follow_symlinks=False):
                        pending.append(Path(item.path))
                    elif item.is_file(follow_symlinks=False):
                        stats["files"] += 1
                        stats["bytes"] += item.stat(follow_symlinks=False).st_size
        except OSError:
            stats["partial"] = True
    return stats


def read_config(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    with path.open("rb") as stream:
        return tomllib.load(stream)


def skill_stats(skills_dir: Path) -> dict[str, Any]:
    entries = sorted(skills_dir.iterdir()) if skills_dir.is_dir() else []
    symlinks = [entry for entry in entries if entry.is_symlink()]
    valid = [entry for entry in entries if (entry / "SKILL.md").is_file()]
    broken = [entry.name for entry in symlinks if not entry.exists()]
    return {
        "entries": len(entries),
        "valid": len(valid),
        "symlinks": len(symlinks),
        "broken_symlinks": broken,
    }


def section_size(text: str, start: str, end: str) -> int:
    begin = text.find(start)
    if begin < 0:
        return 0
    finish = text.find(end, begin)
    if finish < 0:
        finish = len(text)
    else:
        finish += len(end)
    return len(text[begin:finish].encode("utf-8"))


def serialized_bytes(value: Any) -> int:
    return len(
        json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    )


def serialized_chars(value: Any) -> int:
    return len(json.dumps(value, ensure_ascii=False, separators=(",", ":")))


def usage_values(value: Any) -> dict[str, int]:
    source = value if isinstance(value, dict) else {}
    return {
        field: source.get(field, 0) if isinstance(source.get(field, 0), int) else 0
        for field in TOKEN_FIELDS
    }


def ratio(numerator: int, denominator: int | None) -> float | None:
    if denominator is None or denominator <= 0:
        return None
    return round(numerator / denominator, 4)


def call_fingerprint(name: str, namespace: str | None, arguments: Any) -> str:
    serialized = json.dumps(
        [namespace, name, arguments],
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def infer_tool_source(
    name: str,
    namespace: str | None,
    known_sources: dict[str, str],
) -> str:
    if namespace:
        return namespace
    if name in known_sources:
        return known_sources[name]
    if name in COLLABORATION_TOOLS:
        return "collaboration"
    if name.startswith("mcp__"):
        return name.rsplit("__", 1)[0]
    if "__" in name:
        return name.split("__", 1)[0]
    return "functions"


def display_tool_name(name: str, namespace: str | None) -> str:
    return f"{namespace}.{name}" if namespace else name


def attachment_type(block: Any) -> str | None:
    if not isinstance(block, dict):
        return None
    block_type = block.get("type")
    if not isinstance(block_type, str) or block_type in TEXT_BLOCK_TYPES:
        return None
    return block_type


def bounded_items(
    items: list[dict[str, Any]],
    limit: int,
    *,
    preserve_ends: bool = True,
) -> dict[str, Any]:
    if len(items) <= limit:
        returned = items
    elif preserve_ends:
        head = limit // 2
        returned = items[:head] + items[-(limit - head) :]
    else:
        returned = items[:limit]
    return {
        "total": len(items),
        "returned": len(returned),
        "truncated": len(returned) < len(items),
        "items": returned,
    }


def session_stats(
    path: Path | None,
    detail_limit: int = DEFAULT_DETAIL_LIMIT,
) -> dict[str, Any] | None:
    if path is None:
        return None
    first_usage = None
    last_usage = None
    last_thread_usage = None
    context_window = None
    initial_tools_chars = 0
    initial_message_chars: dict[str, int] = {}
    initial_message_bytes: dict[str, int] = {}
    memory_prompt_bytes = 0
    skills_prompt_bytes = 0
    agents_prompt_bytes = 0
    before_first_usage = True
    parse_errors = 0

    known_tool_sources: dict[str, str] = {}
    tool_definition_sources: dict[str, dict[str, int]] = {}
    top_level_tool_counts: Counter[str] = Counter()
    top_level_source_counts: Counter[str] = Counter()
    nested_tool_reference_counts: Counter[str] = Counter()
    nested_source_reference_counts: Counter[str] = Counter()
    call_fingerprints: dict[str, dict[str, Any]] = {}
    call_lookup: dict[str, tuple[str, str]] = {}
    poll_calls = 0
    poll_references = 0

    tool_output_count = 0
    tool_output_bytes = 0
    tool_output_types: dict[str, int] = {}
    tool_output_by_tool: dict[str, dict[str, Any]] = {}
    largest_tool_outputs: list[dict[str, Any]] = []

    turn_order: dict[str, int] = {}
    turn_states: dict[str, dict[str, Any]] = {}
    usage_timeline: list[dict[str, Any]] = []
    uncached_peaks: list[dict[str, int]] = []
    measured_calls = 0
    measured_uncached_tokens = 0
    cache_ratio_drops: list[dict[str, Any]] = []
    previous_cache_ratio = None
    compactions: list[dict[str, Any]] = []

    attachment_counts: Counter[str] = Counter()
    attachment_bytes: Counter[str] = Counter()
    attachment_fingerprints: Counter[tuple[str, str]] = Counter()

    collaboration_calls = 0
    spawn_calls = 0
    subagent_activity_events = 0
    communication_events = 0
    current_turn_id = "unknown-turn"

    def ensure_turn(turn_id: str, **metadata: Any) -> dict[str, Any]:
        if turn_id not in turn_order:
            turn_order[turn_id] = len(turn_order) + 1
            turn_states[turn_id] = {
                "turn": turn_order[turn_id],
                "model": None,
                "effort": None,
                "model_calls": 0,
                "first_input_tokens": None,
                "last_input_tokens": None,
                "peak_input_tokens": 0,
                "totals": usage_values({}),
                "compactions": 0,
            }
        state = turn_states[turn_id]
        for key in ("model", "effort"):
            if metadata.get(key) is not None:
                state[key] = metadata[key]
        return state

    with path.open(encoding="utf-8") as stream:
        for line in stream:
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                parse_errors += 1
                continue
            item_type = item.get("type")
            payload = item.get("payload", {})

            if item_type == "session_meta":
                raw_window = payload.get("context_window")
                context_window = raw_window if isinstance(raw_window, int) else None
                continue

            if item_type == "turn_context":
                turn_id = str(payload.get("turn_id") or current_turn_id)
                current_turn_id = turn_id
                ensure_turn(
                    turn_id,
                    model=payload.get("model"),
                    effort=payload.get("effort"),
                )
                continue

            if item_type == "token_usage_record":
                usage = usage_values(payload.get("usage"))
                if first_usage is None:
                    first_usage = usage
                last_usage = usage
                thread_usage = usage_values(payload.get("thread_token_usage"))
                if any(thread_usage.values()):
                    last_thread_usage = thread_usage
                before_first_usage = False
                turn_id = str(payload.get("turn_id") or current_turn_id)
                current_turn_id = turn_id
                state = ensure_turn(turn_id, model=payload.get("model"))
                state["model_calls"] += 1
                state["first_input_tokens"] = (
                    usage["input_tokens"]
                    if state["first_input_tokens"] is None
                    else state["first_input_tokens"]
                )
                state["last_input_tokens"] = usage["input_tokens"]
                state["peak_input_tokens"] = max(
                    state["peak_input_tokens"], usage["input_tokens"]
                )
                turn_totals = usage_values(payload.get("turn_token_usage"))
                state["totals"] = turn_totals if any(turn_totals.values()) else {
                    field: state["totals"][field] + usage[field]
                    for field in TOKEN_FIELDS
                }
                cache_hit_ratio = ratio(
                    usage["cached_input_tokens"], usage["input_tokens"]
                )
                timeline_item = {
                    "record_ordinal": item.get("ordinal"),
                    "turn": state["turn"],
                    "call": state["model_calls"],
                    **usage,
                    "uncached_input_tokens": max(
                        usage["input_tokens"] - usage["cached_input_tokens"], 0
                    ),
                    "cache_hit_ratio": cache_hit_ratio,
                    "context_window_utilization": ratio(
                        usage["input_tokens"], context_window
                    ),
                }
                usage_timeline.append(timeline_item)
                raw = payload.get("usage")
                if isinstance(raw, dict):
                    inputs, cached = raw.get("input_tokens"), raw.get("cached_input_tokens")
                    if type(inputs) is int and type(cached) is int and 0 <= cached <= inputs:
                        measured_calls += 1
                        delta = inputs - cached
                        measured_uncached_tokens += delta
                        if delta:
                            uncached_peaks.append({"turn": state["turn"], "call": state["model_calls"],
                                                   "uncached_input_tokens": delta})
                            uncached_peaks.sort(key=lambda p: p["uncached_input_tokens"], reverse=True)
                            del uncached_peaks[3:]
                if (
                    previous_cache_ratio is not None
                    and cache_hit_ratio is not None
                    and previous_cache_ratio - cache_hit_ratio >= 0.2
                ):
                    cache_ratio_drops.append(
                        {
                            "record_ordinal": item.get("ordinal"),
                            "turn": state["turn"],
                            "from": previous_cache_ratio,
                            "to": cache_hit_ratio,
                        }
                    )
                if cache_hit_ratio is not None:
                    previous_cache_ratio = cache_hit_ratio
                continue

            if item_type == "compacted":
                latest = payload.get("latest_token_usage_record", {})
                latest_payload = (
                    latest.get("payload", latest) if isinstance(latest, dict) else {}
                )
                turn_id = str(latest_payload.get("turn_id") or current_turn_id)
                state = ensure_turn(turn_id)
                state["compactions"] += 1
                entry = {
                    "record_ordinal": item.get("ordinal"),
                    "turn": state["turn"],
                    "window_number": payload.get("window_number"),
                    "replacement_history_items": len(
                        payload.get("replacement_history", [])
                        if isinstance(payload.get("replacement_history", []), list)
                        else []
                    ),
                    "replacement_history_bytes": serialized_bytes(
                        payload.get("replacement_history", [])
                    ),
                    "retained_context_bytes": serialized_bytes(
                        payload.get("retained_context", {})
                    ),
                    "metadata_bytes": serialized_bytes(
                        payload.get("replacement_history_metadata", [])
                    ),
                }
                compactions.append(entry)
                continue

            if item_type == "inter_agent_communication_metadata":
                communication_events += 1
                continue

            if item_type == "event_msg":
                event_item = payload.get("item", {})
                if (
                    payload.get("type") == "item_completed"
                    and isinstance(event_item, dict)
                    and event_item.get("type") == "SubAgentActivity"
                ):
                    subagent_activity_events += 1
                continue

            if item_type != "response_item":
                continue

            payload_type = payload.get("type", "")
            if payload_type == "additional_tools":
                tools = payload.get("tools", [])
                if before_first_usage:
                    initial_tools_chars += serialized_chars(tools)
                for source_definition in tools if isinstance(tools, list) else []:
                    if not isinstance(source_definition, dict):
                        continue
                    source = str(source_definition.get("name") or "unknown")
                    children = source_definition.get("tools", [])
                    child_names = [
                        str(tool.get("name"))
                        for tool in children
                        if isinstance(tool, dict) and tool.get("name")
                    ]
                    for child_name in child_names:
                        known_tool_sources[child_name] = source
                    source_stats = tool_definition_sources.setdefault(
                        source,
                        {
                            "events": 0,
                            "initial_events": 0,
                            "late_events": 0,
                            "tools": 0,
                            "serialized_chars": 0,
                        },
                    )
                    source_stats["events"] += 1
                    source_stats[
                        "initial_events" if before_first_usage else "late_events"
                    ] += 1
                    source_stats["tools"] += len(child_names)
                    source_stats["serialized_chars"] += serialized_chars(
                        source_definition
                    )

            if payload_type in {"custom_tool_call", "function_call"}:
                name = str(payload.get("name") or "unknown")
                namespace_value = payload.get("namespace")
                namespace = str(namespace_value) if namespace_value else None
                source = infer_tool_source(name, namespace, known_tool_sources)
                display_name = display_tool_name(name, namespace)
                top_level_tool_counts[display_name] += 1
                top_level_source_counts[source] += 1
                if name in POLL_TOOLS:
                    poll_calls += 1
                if source == "collaboration" or name in COLLABORATION_TOOLS:
                    collaboration_calls += 1
                if name == "spawn_agent":
                    spawn_calls += 1
                arguments = (
                    payload.get("input")
                    if "input" in payload
                    else payload.get("arguments")
                )
                fingerprint = call_fingerprint(name, namespace, arguments)
                group = call_fingerprints.setdefault(
                    fingerprint,
                    {"tool": display_name, "source": source, "calls": 0},
                )
                group["calls"] += 1
                call_id = payload.get("call_id")
                if isinstance(call_id, str):
                    call_lookup[call_id] = (display_name, source)
                if name == "exec" and isinstance(arguments, str):
                    for nested_name in NESTED_TOOL_PATTERN.findall(arguments):
                        nested_source = infer_tool_source(
                            nested_name, None, known_tool_sources
                        )
                        nested_tool_reference_counts[nested_name] += 1
                        nested_source_reference_counts[nested_source] += 1
                        if nested_name in POLL_TOOLS:
                            poll_references += 1

            if payload_type.endswith("_call_output"):
                output_bytes = serialized_bytes(payload.get("output"))
                tool_output_count += 1
                tool_output_bytes += output_bytes
                tool_output_types[payload_type] = tool_output_types.get(payload_type, 0) + 1
                tool_name, tool_source = call_lookup.get(
                    payload.get("call_id"), ("unknown", "unknown")
                )
                by_tool = tool_output_by_tool.setdefault(
                    tool_name,
                    {"source": tool_source, "count": 0, "bytes": 0},
                )
                by_tool["count"] += 1
                by_tool["bytes"] += output_bytes
                largest_tool_outputs.append(
                    {
                        "ordinal": item.get("ordinal"),
                        "type": payload_type,
                        "tool": tool_name,
                        "source": tool_source,
                        "bytes": output_bytes,
                    }
                )
            if payload.get("type") == "message":
                content = payload.get("content", [])
                for block in content if isinstance(content, list) else []:
                    block_type = attachment_type(block)
                    if block_type is None:
                        continue
                    block_bytes = serialized_bytes(block)
                    attachment_counts[block_type] += 1
                    attachment_bytes[block_type] += block_bytes
                    fingerprint = hashlib.sha256(
                        json.dumps(
                            block,
                            ensure_ascii=False,
                            sort_keys=True,
                            separators=(",", ":"),
                        ).encode("utf-8")
                    ).hexdigest()
                    attachment_fingerprints[(block_type, fingerprint)] += 1
                if before_first_usage:
                    role = payload.get("role", "unknown")
                    text = "".join(
                        block.get("text", "")
                        for block in content
                        if isinstance(block, dict)
                    )
                    initial_message_chars[role] = (
                        initial_message_chars.get(role, 0) + len(text)
                    )
                    initial_message_bytes[role] = (
                        initial_message_bytes.get(role, 0)
                        + len(text.encode("utf-8"))
                    )
                    memory_prompt_bytes += section_size(
                        text,
                        "## Memory",
                        "========= MEMORY_SUMMARY ENDS =========",
                    )
                    skills_prompt_bytes += section_size(
                        text,
                        "<skills_instructions>",
                        "</skills_instructions>",
                    )
                    agents_start = text.find("# AGENTS.md instructions for")
                    if agents_start >= 0 and text.find("</INSTRUCTIONS>", agents_start) >= 0:
                        agents_prompt_bytes += section_size(
                            text,
                            "# AGENTS.md instructions for",
                            "</INSTRUCTIONS>",
                        )

    if last_thread_usage is None:
        last_thread_usage = {
            field: sum(point[field] for point in usage_timeline)
            for field in TOKEN_FIELDS
        }

    large_outputs = [item["bytes"] for item in largest_tool_outputs if item["bytes"] > 16 * 1024]
    peak_tokens = sum(item["uncached_input_tokens"] for item in uncached_peaks)
    turn_summaries = sorted(turn_states.values(), key=lambda state: state["turn"])
    duplicate_groups = sorted(
        (
            {
                **group,
                "extra_calls": group["calls"] - 1,
            }
            for group in call_fingerprints.values()
            if group["calls"] > 1
        ),
        key=lambda group: (-group["extra_calls"], group["tool"]),
    )
    duplicate_attachment_blocks = sum(
        count - 1 for count in attachment_fingerprints.values() if count > 1
    )
    peak_input_tokens = max(
        (point["input_tokens"] for point in usage_timeline), default=0
    )
    compaction_totals = {
        "replacement_history_bytes": sum(
            entry["replacement_history_bytes"] for entry in compactions
        ),
        "retained_context_bytes": sum(
            entry["retained_context_bytes"] for entry in compactions
        ),
        "metadata_bytes": sum(entry["metadata_bytes"] for entry in compactions),
    }

    return {
        "source": "session-jsonl",
        "parse_errors": parse_errors,
        "first_usage": first_usage,
        "last_usage": last_usage,
        "usage": {
            "model_calls": len(usage_timeline),
            "turns": len(turn_summaries),
            "thread_totals": last_thread_usage,
            "timeline": bounded_items(usage_timeline, detail_limit),
        },
        "turns": bounded_items(turn_summaries, detail_limit),
        "context": {
            "window_tokens": context_window,
            "peak_input_tokens": peak_input_tokens,
            "peak_utilization": ratio(peak_input_tokens, context_window),
        },
        "prompt_cache": {
            "uncached_peaks": {"items": uncached_peaks, "measured_calls": measured_calls,
                               "observed_uncached_tokens": measured_uncached_tokens if measured_calls else None,
                               "share": ratio(peak_tokens, measured_uncached_tokens)},
            "input_tokens": last_thread_usage["input_tokens"],
            "cached_input_tokens": last_thread_usage["cached_input_tokens"],
            "uncached_input_tokens": max(
                last_thread_usage["input_tokens"]
                - last_thread_usage["cached_input_tokens"],
                0,
            ),
            "cache_write_input_tokens": last_thread_usage[
                "cache_write_input_tokens"
            ],
            "hit_ratio": ratio(
                last_thread_usage["cached_input_tokens"],
                last_thread_usage["input_tokens"],
            ),
            "material_hit_ratio_drops": bounded_items(
                cache_ratio_drops, detail_limit
            ),
        },
        "compactions": {
            "count": len(compactions),
            "events": bounded_items(compactions, detail_limit),
            "totals": compaction_totals,
        },
        "initial_tools_serialized_chars": initial_tools_chars,
        "initial_message_chars_by_role": initial_message_chars,
        "initial_message_bytes_by_role": initial_message_bytes,
        "memory_prompt_bytes": memory_prompt_bytes,
        "skills_prompt_bytes": skills_prompt_bytes,
        "agents_prompt_bytes": agents_prompt_bytes,
        "tool_definitions": {
            "sources": len(tool_definition_sources),
            "events": sum(
                source["events"] for source in tool_definition_sources.values()
            ),
            "initial_events": sum(
                source["initial_events"]
                for source in tool_definition_sources.values()
            ),
            "late_events": sum(
                source["late_events"] for source in tool_definition_sources.values()
            ),
            "tools": sum(
                source["tools"] for source in tool_definition_sources.values()
            ),
            "serialized_chars": sum(
                source["serialized_chars"]
                for source in tool_definition_sources.values()
            ),
            "by_source": dict(sorted(tool_definition_sources.items())),
        },
        "tool_calls": {
            "top_level": sum(top_level_tool_counts.values()),
            "by_tool": dict(sorted(top_level_tool_counts.items())),
            "by_source": dict(sorted(top_level_source_counts.items())),
            "nested_references": {
                "count": sum(nested_tool_reference_counts.values()),
                "by_tool": dict(sorted(nested_tool_reference_counts.items())),
                "by_source": dict(sorted(nested_source_reference_counts.items())),
            },
            "poll_calls": poll_calls,
            "poll_references": poll_references,
            "exact_repeat_candidates": bounded_items(
                duplicate_groups,
                detail_limit,
                preserve_ends=False,
            ),
            "exact_repeat_extra_calls": sum(
                group["extra_calls"] for group in duplicate_groups
            ),
        },
        "tool_outputs": {
            "over_16kib": {"count": len(large_outputs), "bytes": sum(large_outputs),
                           "byte_share": ratio(sum(large_outputs), tool_output_bytes)},
            "count": tool_output_count,
            "bytes": tool_output_bytes,
            "by_type": dict(sorted(tool_output_types.items())),
            "by_tool": dict(sorted(tool_output_by_tool.items())),
            "largest": sorted(
                largest_tool_outputs,
                key=lambda output: output["bytes"],
                reverse=True,
            )[:5],
        },
        "subagents": {
            "spawn_calls": spawn_calls,
            "collaboration_calls": collaboration_calls,
            "activity_events": subagent_activity_events,
            "communication_events": communication_events,
            "inherited_context_bytes_available": False,
        },
        "attachments": {
            "count": sum(attachment_counts.values()),
            "bytes": sum(attachment_bytes.values()),
            "by_type": {
                block_type: {
                    "count": attachment_counts[block_type],
                    "bytes": attachment_bytes[block_type],
                }
                for block_type in sorted(attachment_counts)
            },
            "duplicate_blocks": duplicate_attachment_blocks,
        },
    }


def build_report(
    codex_home: Path,
    agents_home: Path,
    session: Path | None,
    detail_limit: int = DEFAULT_DETAIL_LIMIT,
    skip_tree_sizes: bool = False,
) -> dict[str, Any]:
    config_path = codex_home / "config.toml"
    config = read_config(config_path)
    plugins = config.get("plugins", {})
    enabled = sorted(name for name, value in plugins.items() if value.get("enabled") is True)
    disabled = sorted(name for name, value in plugins.items() if value.get("enabled") is False)
    hook_states = config.get("hooks", {}).get("state", {})
    plugin_hook_prefixes = sorted(
        {
            key.split(":hooks/", 1)[0]
            for key in hook_states
            if ":hooks/" in key and not key.startswith("/")
        }
    )
    skill_config = config.get("skills", {}).get("config", [])
    memory_dir = codex_home / "memories"

    return {
        "config": {
            "declared_tables": {
                key: len(config[key]) if isinstance(config.get(key), dict) else 0
                for key in ("mcp_servers", "apps", "profiles", "model_providers", "projects")
            },
            "exists": config_path.is_file(),
            "bytes": config_path.stat().st_size if config_path.is_file() else 0,
            "features": {
                key: value
                for key, value in config.get("features", {}).items()
                if isinstance(value, bool)
            },
            "marketplaces": sorted(config.get("marketplaces", {}).keys()),
        },
        "plugins": {
            "enabled": enabled,
            "disabled": disabled,
            "browser_bundle": {
                name: plugins.get(name, {}).get("enabled") for name in BROWSER_PLUGINS
            },
            "cache": None if skip_tree_sizes else tree_stats(codex_home / "plugins" / "cache"),
        },
        "hooks": {
            "trusted_states": len(hook_states),
            "plugin_state_prefixes": plugin_hook_prefixes,
        },
        "memory": {
            "feature_enabled": config.get("features", {}).get("memories"),
            "generate": config.get("memories", {}).get("generate_memories"),
            "use": config.get("memories", {}).get("use_memories"),
            "summary_bytes": (
                (memory_dir / "memory_summary.md").stat().st_size
                if (memory_dir / "memory_summary.md").is_file()
                else 0
            ),
            "registry_bytes": (
                (memory_dir / "MEMORY.md").stat().st_size
                if (memory_dir / "MEMORY.md").is_file()
                else 0
            ),
            "tree": None if skip_tree_sizes else tree_stats(memory_dir),
        },
        "skills": {
            **skill_stats(agents_home / "skills"),
            "configured": len(skill_config),
            "configured_disabled": sorted(
                Path(item.get("path", "")).parent.name
                for item in skill_config
                if item.get("enabled") is False
            ),
        },
        "session": session_stats(session, detail_limit),
    }


def format_text(report: dict[str, Any]) -> str:
    plugins = report["plugins"]
    memory = report["memory"]
    skills = report["skills"]
    lines = [
        "Codex context audit (read-only)",
        f"config: {report['config']['bytes']} bytes",
        f"declared config entries: {report['config']['declared_tables']}",
        f"plugins: {len(plugins['enabled'])} enabled, {len(plugins['disabled'])} disabled",
        f"browser bundle: {plugins['browser_bundle']}",
        (
            "memory: "
            f"summary={memory['summary_bytes']} bytes, "
            f"registry={memory['registry_bytes']} bytes"
        ),
        (
            "global skills: "
            f"entries={skills['entries']}, valid={skills['valid']}, "
            f"symlinks={skills['symlinks']}, broken={len(skills['broken_symlinks'])}"
        ),
        f"hook states: {report['hooks']['trusted_states']}",
    ]
    for label, stats in (("plugin cache", plugins["cache"]), ("memory tree", memory["tree"])):
        if stats and stats["partial"]:
            lines.append(f"{label}: partial size ({stats['bytes']} bytes observed)")
    if report["session"]:
        session = report["session"]
        first = session.get("first_usage") or {}
        last = session.get("last_usage") or {}
        usage = session["usage"]
        totals = usage["thread_totals"]
        prompt_cache = session["prompt_cache"]
        context = session["context"]
        compactions = session["compactions"]
        definitions = session["tool_definitions"]
        calls = session["tool_calls"]
        subagents = session["subagents"]
        attachments = session["attachments"]
        lines.extend(
            [
                (
                    "session first usage: "
                    f"input={first.get('input_tokens')}, cached={first.get('cached_input_tokens')}"
                ),
                (
                    "session last usage: "
                    f"input={last.get('input_tokens')}, cached={last.get('cached_input_tokens')}"
                ),
                (
                    "session usage totals: "
                    f"turns={usage['turns']}, calls={usage['model_calls']}, "
                    f"input={totals['input_tokens']}, "
                    f"cached={totals['cached_input_tokens']}, "
                    f"cache_hit={prompt_cache['hit_ratio']}, "
                    f"output={totals['output_tokens']}, "
                    f"reasoning={totals['reasoning_output_tokens']}"
                ),
                (
                    "session context: "
                    f"window={context['window_tokens']}, "
                    f"peak_input={context['peak_input_tokens']}, "
                    f"peak_utilization={context['peak_utilization']}"
                ),
                (
                    "session compactions: "
                    f"count={compactions['count']}, "
                    "replacement="
                    f"{compactions['totals']['replacement_history_bytes']} bytes, "
                    f"retained={compactions['totals']['retained_context_bytes']} bytes"
                ),
                (
                    "session prompt proxies: "
                    f"tools={session['initial_tools_serialized_chars']} chars, "
                    f"memory={session['memory_prompt_bytes']} bytes, "
                    f"skills={session['skills_prompt_bytes']} bytes, "
                    f"AGENTS={session['agents_prompt_bytes']} bytes"
                ),
                (
                    "session tool definitions: "
                    f"sources={definitions['sources']}, tools={definitions['tools']}, "
                    f"chars={definitions['serialized_chars']}, "
                    f"late_loads={definitions['late_events']}"
                ),
                (
                    "session tool calls: "
                    f"top_level={calls['top_level']}, "
                    f"nested_refs={calls['nested_references']['count']}, "
                    f"polls={calls['poll_calls']}, "
                    f"poll_refs={calls['poll_references']}, "
                    f"exact_repeat_extra={calls['exact_repeat_extra_calls']}"
                ),
                (
                    "session tool outputs: "
                    f"count={session['tool_outputs']['count']}, "
                    f"bytes={session['tool_outputs']['bytes']}"
                ),
                (
                    "session subagents: "
                    f"spawns={subagents['spawn_calls']}, "
                    f"collaboration_calls={subagents['collaboration_calls']}, "
                    f"activity_events={subagents['activity_events']}"
                ),
                (
                    "session attachments: "
                    f"count={attachments['count']}, bytes={attachments['bytes']}, "
                    f"duplicate_blocks={attachments['duplicate_blocks']}"
                ),
            ]
        )
        if session["parse_errors"]:
            lines.append(f"session parse errors: {session['parse_errors']}")
        large = session["tool_outputs"]["over_16kib"]
        peaks = prompt_cache["uncached_peaks"]
        lines.append(f"large outputs (>16 KiB): {large['count']} results, {large['bytes']} bytes, "
                     f"byte share={large['byte_share']}")
        positions = ", ".join(f"T{p['turn']}/C{p['call']}={p['uncached_input_tokens']}" for p in peaks["items"])
        lines.append(f"uncached peaks: {positions or 'none'}, share={peaks['share']}, "
                     f"observed uncached tokens={peaks['observed_uncached_tokens']}, "
                     f"measured calls={peaks['measured_calls']}/{usage['model_calls']}")
        if peaks["measured_calls"] < usage["model_calls"]:
            lines.append("partial cache coverage: observed uncached tokens cover measured calls only")
    return "\n".join(lines)


def detail_limit(value: str) -> int:
    parsed = int(value)
    if not 1 <= parsed <= 200:
        raise argparse.ArgumentTypeError("detail limit must be between 1 and 200")
    return parsed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--codex-home",
        type=Path,
        default=Path(os.environ.get("CODEX_HOME", "~/.codex")).expanduser(),
    )
    parser.add_argument(
        "--agents-home",
        type=Path,
        default=Path(os.environ.get("AGENTS_HOME", "~/.agents")).expanduser(),
    )
    parser.add_argument("--session", type=Path)
    parser.add_argument("--skip-tree-sizes", action="store_true", help="defer storage scans to inventory_codex.py")
    parser.add_argument(
        "--detail-limit",
        type=detail_limit,
        default=DEFAULT_DETAIL_LIMIT,
        help="maximum returned items per dynamic detail list (1-200)",
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = build_report(
        args.codex_home,
        args.agents_home,
        args.session,
        args.detail_limit,
        args.skip_tree_sizes,
    )
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(format_text(report))


if __name__ == "__main__":
    main()
