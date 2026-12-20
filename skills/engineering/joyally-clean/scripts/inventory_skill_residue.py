"""Read-only inventory of unregistered directories in a catalog-backed Skill repository."""

import argparse
import collections
import json
import os
from pathlib import Path
import stat
import subprocess


GENERATED_NAMES = {"node_modules", ".next", "__pycache__", ".DS_Store", ".pytest_cache"}
SAMPLE_LIMIT = 12


def git(repo, *args):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repo), *args],
        capture_output=True, check=True,
    )
    return os.fsdecode(result.stdout)


def catalog_paths(repo):
    catalog = repo / "catalog.json"
    if catalog.is_symlink() or not catalog.is_file():
        raise ValueError("expected a real catalog.json file")
    rows = json.loads(catalog.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise ValueError("catalog must contain a list of path entries")
    paths = set()
    for row in rows:
        value = row.get("path") if isinstance(row, dict) else None
        if not isinstance(value, str):
            raise ValueError("catalog entry must contain a string path")
        path = Path(value)
        if path.is_absolute() or len(path.parts) != 3 or path.parts[0] != "skills" or ".." in path.parts:
            raise ValueError("expected catalog paths in skills/<category>/<name>")
        if path in paths:
            raise ValueError("duplicate catalog path")
        paths.add(path)
    return paths


def allocated_kib(path):
    try:
        result = subprocess.run(["du", "-skx", str(path)], capture_output=True, text=True, timeout=15)
        if result.returncode == 0:
            return int(result.stdout.split(maxsplit=1)[0])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        pass
    return None


def sample_tree(root, device, max_entries):
    review, generated, links, unchecked = [], [], [], []
    visited = 0
    pending = [root]
    bounded = False
    nested_git = False

    def sample(target, path):
        if len(target) < SAMPLE_LIMIT:
            target.append(str(path.relative_to(root)))

    while pending and not bounded:
        directory = pending.pop()
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    if visited >= max_entries:
                        bounded = True
                        break
                    visited += 1
                    path = Path(entry.path)
                    try:
                        info = entry.stat(follow_symlinks=False)
                    except OSError:
                        sample(unchecked, path)
                        continue
                    if entry.name == ".git":
                        nested_git = True
                        sample(review, path)
                    elif stat.S_ISLNK(info.st_mode):
                        sample(links, path)
                    elif info.st_dev != device:
                        sample(unchecked, path)
                    elif entry.name in GENERATED_NAMES:
                        sample(generated, path)
                    elif stat.S_ISDIR(info.st_mode):
                        pending.append(path)
                    else:
                        sample(review, path)
        except OSError:
            sample(unchecked, directory)
    return {
        "review_path_samples": review,
        "generated_name_samples_uninspected": generated,
        "symlink_samples_not_followed": links,
        "unchecked_path_samples": unchecked,
        "nested_git_indicator": nested_git,
        "visited_entries": visited,
        "scan_bounded": bounded,
    }


def inventory(repo, max_entries):
    repo = repo.resolve(strict=True)
    if Path(git(repo, "rev-parse", "--show-toplevel").strip()).resolve() != repo:
        raise ValueError("--repo must be the actual Git repository root")
    registered = catalog_paths(repo)
    root = repo / "skills"
    root_stat = root.lstat()
    if not stat.S_ISDIR(root_stat.st_mode):
        raise ValueError("expected a real skills directory")
    tracked = collections.Counter()
    for value in git(repo, "ls-files", "-z", "--", "skills").split("\0"):
        path = Path(value)
        if len(path.parts) >= 3:
            tracked[Path(*path.parts[:3])] += 1

    actual, skipped = {}, []
    for category in sorted(root.iterdir()):
        info = category.lstat()
        if stat.S_ISLNK(info.st_mode) or info.st_dev != root_stat.st_dev:
            skipped.append(str(category.relative_to(repo)))
            continue
        if not stat.S_ISDIR(info.st_mode):
            continue
        for path in sorted(category.iterdir()):
            info = path.lstat()
            relative = path.relative_to(repo)
            if stat.S_ISLNK(info.st_mode) or info.st_dev != root_stat.st_dev:
                skipped.append(str(relative))
            elif stat.S_ISDIR(info.st_mode):
                actual[relative] = info

    def has_entrypoint(relative):
        path = repo / relative / "SKILL.md"
        return path.is_file() and not path.is_symlink()

    missing_entrypoints = sorted(str(p) for p in registered & actual.keys() if not has_entrypoint(p))
    candidates = []
    for relative in sorted(actual.keys() - registered):
        info = actual[relative]
        path = repo / relative
        has_entry = has_entrypoint(relative)
        state = "unregistered_tracked" if tracked[relative] else "unregistered_entrypoint" if has_entry else "residue_candidate"
        candidates.append({
            "path": str(relative),
            "state": state,
            "tracked_files": tracked[relative],
            "has_entrypoint": has_entry,
            "allocated_kib": allocated_kib(path),
            "device": info.st_dev,
            "inode": info.st_ino,
            "mtime_ns": info.st_mtime_ns,
            **sample_tree(path, info.st_dev, max_entries),
        })
    skipped_paths = [repo / path for path in skipped]
    unknown_registered = sorted(str(p) for p in registered - actual.keys() if any((repo / p).is_relative_to(path) for path in skipped_paths))
    return {
        "repo": str(repo),
        "registered_count": len(registered),
        "directory_count": len(actual),
        "catalog_has_uncommitted_changes": bool(git(repo, "status", "--porcelain", "--", "catalog.json").strip()),
        "missing_registered_directories": sorted(str(p) for p in registered - actual.keys() if str(p) not in unknown_registered),
        "registered_missing_entrypoints": missing_entrypoints,
        "uninspected_registered_directories": unknown_registered,
        "uninspected_links_or_other_devices": skipped,
        "unregistered_directories": candidates,
        "read_only": True,
        "requires_retirement_and_consumer_verification": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--max-entries", default=2000, type=int, help="maximum sampled entries per unregistered directory")
    args = parser.parse_args()
    if args.max_entries < 1:
        parser.error("--max-entries must be positive")
    try:
        result = inventory(args.repo, args.max_entries)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error) if not isinstance(error, subprocess.CalledProcessError) else "unable to verify Git repository")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
