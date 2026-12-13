#!/usr/bin/env python3
"""Reject sentence punctuation placed inside Markdown strong delimiters."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


STRONG = re.compile(r"(?<!\*)\*\*(?!\*)(.+?)(?<!\*)\*\*(?!\*)")
SENTENCE_PUNCTUATION = frozenset(".,!?;:，。！？；：、")
FENCE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(`+)(.+?)\1")


def markdown_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            files.extend(sorted(path.rglob("*.md")))
        elif path.is_file():
            files.append(path)
        else:
            raise FileNotFoundError(path)
    return files


def mask_inline_code(line: str) -> str:
    return INLINE_CODE.sub(lambda match: " " * len(match.group(0)), line)


def findings(path: Path) -> list[str]:
    results: list[str] = []
    fence_marker: tuple[str, int] | None = None
    frontmatter = False

    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line_number == 1 and raw_line == "---":
            frontmatter = True
            continue
        if frontmatter:
            if raw_line == "---":
                frontmatter = False
            continue

        fence = FENCE.match(raw_line)
        if fence_marker is None and fence:
            marker = fence.group(1)
            fence_marker = (marker[0], len(marker))
            continue
        if fence_marker is not None:
            marker, minimum = fence_marker
            closing = re.compile(rf"^[ \t]{{0,3}}{re.escape(marker)}{{{minimum},}}[ \t]*$")
            if closing.match(raw_line):
                fence_marker = None
            continue

        line = mask_inline_code(raw_line)
        for match in STRONG.finditer(line):
            content = match.group(1)
            if content and content[-1] in SENTENCE_PUNCTUATION:
                column = match.start() + 1
                results.append(
                    f"{path}:{line_number}:{column}: move {content[-1]!r} after the closing **"
                )
    return results


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check that sentence punctuation stays outside Markdown **strong** spans."
    )
    parser.add_argument("paths", nargs="+", type=Path, help="Markdown file or directory")
    args = parser.parse_args()

    try:
        files = markdown_files(args.paths)
    except FileNotFoundError as error:
        print(f"path not found: {error}", file=sys.stderr)
        return 2

    problems = [problem for path in files for problem in findings(path)]
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1

    print(f"Markdown emphasis check passed: {len(files)} file(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
