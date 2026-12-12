#!/usr/bin/env python3
"""Read-only audit of Codex context and local configuration overhead."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tomllib
from typing import Any


BROWSER_PLUGINS = (
    "browser@openai-bundled",
    "chrome@openai-bundled",
    "computer-use@openai-bundled",
    "unified-computer-use@openai-bundled",
)


def tree_stats(path: Path) -> dict[str, int]:
    total = 0
    files = 0
    if not path.exists():
        return {"bytes": 0, "files": 0}
    for item in path.rglob("*"):
        if item.is_symlink() or not item.is_file():
            continue
        try:
            total += item.stat().st_size
            files += 1
        except OSError:
            continue
    return {"bytes": total, "files": files}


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


def session_stats(path: Path | None) -> dict[str, Any] | None:
    if path is None:
        return None
    first_usage = None
    last_usage = None
    initial_tools_chars = 0
    initial_message_chars: dict[str, int] = {}
    memory_prompt_bytes = 0
    skills_prompt_bytes = 0
    before_first_usage = True
    tool_output_count = 0
    tool_output_bytes = 0
    tool_output_types: dict[str, int] = {}
    largest_tool_outputs: list[dict[str, Any]] = []

    with path.open(encoding="utf-8") as stream:
        for line in stream:
            item = json.loads(line)
            if item.get("type") == "token_usage_record":
                usage = item.get("payload", {}).get("usage", {})
                if first_usage is None:
                    first_usage = usage
                last_usage = usage
                before_first_usage = False
                continue
            if item.get("type") != "response_item":
                continue
            payload = item.get("payload", {})
            payload_type = payload.get("type", "")
            if payload_type.endswith("_call_output"):
                serialized_bytes = len(
                    json.dumps(
                        payload.get("output"),
                        ensure_ascii=False,
                        separators=(",", ":"),
                    ).encode("utf-8")
                )
                tool_output_count += 1
                tool_output_bytes += serialized_bytes
                tool_output_types[payload_type] = tool_output_types.get(payload_type, 0) + 1
                largest_tool_outputs.append(
                    {
                        "ordinal": item.get("ordinal"),
                        "type": payload_type,
                        "bytes": serialized_bytes,
                    }
                )
            if not before_first_usage:
                continue
            if payload.get("type") == "additional_tools":
                initial_tools_chars += len(
                    json.dumps(
                        payload.get("tools", []),
                        ensure_ascii=False,
                        separators=(",", ":"),
                    )
                )
            if payload.get("type") != "message":
                continue
            role = payload.get("role", "unknown")
            text = "".join(
                block.get("text", "")
                for block in payload.get("content", [])
                if isinstance(block, dict)
            )
            initial_message_chars[role] = initial_message_chars.get(role, 0) + len(text)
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

    return {
        "file": path.name,
        "first_usage": first_usage,
        "last_usage": last_usage,
        "initial_tools_serialized_chars": initial_tools_chars,
        "initial_message_chars_by_role": initial_message_chars,
        "memory_prompt_bytes": memory_prompt_bytes,
        "skills_prompt_bytes": skills_prompt_bytes,
        "tool_outputs": {
            "count": tool_output_count,
            "bytes": tool_output_bytes,
            "by_type": dict(sorted(tool_output_types.items())),
            "largest": sorted(
                largest_tool_outputs,
                key=lambda output: output["bytes"],
                reverse=True,
            )[:5],
        },
    }


def build_report(codex_home: Path, agents_home: Path, session: Path | None) -> dict[str, Any]:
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
            "cache": tree_stats(codex_home / "plugins" / "cache"),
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
            "tree": tree_stats(memory_dir),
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
        "session": session_stats(session),
    }


def format_text(report: dict[str, Any]) -> str:
    plugins = report["plugins"]
    memory = report["memory"]
    skills = report["skills"]
    lines = [
        "Codex context audit (read-only)",
        f"config: {report['config']['bytes']} bytes",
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
    if report["session"]:
        session = report["session"]
        first = session.get("first_usage") or {}
        last = session.get("last_usage") or {}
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
                    "session prompt proxies: "
                    f"tools={session['initial_tools_serialized_chars']} chars, "
                    f"memory={session['memory_prompt_bytes']} bytes, "
                    f"skills={session['skills_prompt_bytes']} bytes"
                ),
                (
                    "session tool outputs: "
                    f"count={session['tool_outputs']['count']}, "
                    f"bytes={session['tool_outputs']['bytes']}"
                ),
            ]
        )
    return "\n".join(lines)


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
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = build_report(args.codex_home, args.agents_home, args.session)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(format_text(report))


if __name__ == "__main__":
    main()
