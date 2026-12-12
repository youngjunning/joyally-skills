#!/usr/bin/env python3
"""Bounded metadata-only inventory. Outputs categories, never local entry names."""
import argparse
import json
import os
from pathlib import Path
import stat


# Only descend into classes where size helps a retention decision.
SURFACES = {
    "context": ("AGENTS.md AGENTS.override.md prompts rules agents skills hooks hooks.json config.toml", "review-routes"),
    "integrations": ("plugins marketplaces connectors packages local-tools", "review-dependencies"),
    "memory": ("memories memories_v2", "review-summary"),
    "history": ("sessions archived_sessions history.jsonl session_index.jsonl rollout-migrations", "review-retention"),
    "outputs": ("attachments generated_images visualizations artifacts exports", "review-references"),
    "diagnostics": ("log logs feedback", "review-retention"),
    "backups": ("backups skill-backups", "verify-recovery"),
    "scratch": ("cache tmp shell_snapshots", "check-active-writers"),
    "worktrees": ("worktrees", "git-inventory"),
    "scheduled": ("automations", "review-enabled-jobs"),
    "runtime": ("app-server-control app-server-daemon ipc process_manager node_repl", "host-managed"),
    "profiles": ("auth.json installation_id browser computer-use private mcp-oauth-locks", "protected"),
    "preferences": ("keybindings.json pets ambient-suggestions dictation-history transcription-history.jsonl", "review-retention"),
    "state": ("sqlite", "host-managed"),
}
BY_NAME = {name: group for group, (names, _) in SURFACES.items() for name in names.split()}
OPAQUE = {"worktrees", "profiles", "runtime", "state", "scheduled", "unknown"}


def classify(name):
    if name in BY_NAME:
        return BY_NAME[name]
    if name.startswith(("AGENTS.md.bak", "AGENTS.md.backup", "config.toml.bak")):
        return "backups"
    if name.endswith((".sqlite", ".sqlite-wal", ".sqlite-shm", ".db", ".db-wal", ".db-shm", ".lock")):
        return "state"
    return "unknown"


def inventory(home, limit=4000):
    rows = {}
    errors = 0
    roots = 0
    root_partial = False

    def measure(entry, row, descend, depth=0):
        if row["visited"] >= limit:
            row["partial"] = True
            return
        row["visited"] += 1
        try:
            info = entry.stat(follow_symlinks=False)
            if stat.S_ISLNK(info.st_mode):
                row["links_skipped"] += 1
            elif stat.S_ISREG(info.st_mode):
                row["regular_bytes"] += info.st_size
            elif descend and stat.S_ISDIR(info.st_mode):
                if depth >= 32 or os.path.ismount(entry.path):
                    row["partial"] = True
                    return
                with os.scandir(entry.path) as children:
                    for child in children:
                        if row["visited"] >= limit:
                            row["partial"] = True
                            break
                        measure(child, row, True, depth + 1)
        except OSError:
            row["errors"] += 1
            row["partial"] = True

    try:
        with os.scandir(home) as entries:
            for entry in entries:
                if roots >= limit:
                    root_partial = True
                    break
                roots += 1
                group = classify(entry.name)
                row = rows.setdefault(group, {
                    "roots": 0, "visited": 0, "regular_bytes": 0, "links_skipped": 0,
                    "partial": False, "errors": 0, "scope": "top-level" if group in OPAQUE else "tree",
                    "next": SURFACES.get(group, ("", "identify-owner"))[1],
                })
                row["roots"] += 1
                measure(entry, row, group not in OPAQUE)
    except OSError:
        errors += 1
        root_partial = True
    return {"root_partial": root_partial, "root_errors": errors, "surfaces": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ.get("CODEX_HOME", "~/.codex")).expanduser())
    parser.add_argument("--entry-limit", type=int, default=4000, help="root entries and visits per category")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    if not 1 <= args.entry_limit <= 50000:
        parser.error("--entry-limit must be 1..50000")
    report = inventory(args.codex_home, args.entry_limit)
    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print("Codex storage inventory (logical file bytes observed)")
        for group, row in sorted(report["surfaces"].items()):
            print(f"{group}: {row['roots']} roots, {row['regular_bytes']} bytes, "
                  f"{row['scope']}, partial={row['partial']}, next={row['next']}")
        print(f"root_partial={report['root_partial']} errors={report['root_errors']}")
    return int(bool(report["root_errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
