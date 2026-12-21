#!/usr/bin/env python3
"""Validate Joyally Diagrams' standalone palette snapshot and CSS mappings."""

from __future__ import annotations

import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "runtime/diagram"


def relative_luminance(hex_color: str) -> float:
    channels = [int(hex_color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
        for value in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(left: str, right: str) -> float:
    high, low = sorted(
        (relative_luminance(left), relative_luminance(right)), reverse=True
    )
    return (high + 0.05) / (low + 0.05)


def validate() -> None:
    snapshot = json.loads(
        (RUNTIME / "assets/joyally-diagram.tokens.json").read_text("utf-8")
    )
    template = (RUNTIME / "assets/template.html").read_text("utf-8")
    palette_count = 0
    contrast_count = 0

    for mode in ("light", "dark"):
        expected = {key: value.upper() for key, value in snapshot["diagram"][mode].items()}
        for preset in ("classic", "signal-flow", "blueprint", "editorial"):
            selector = (
                ("" if preset == "classic" else f'[data-preset="{preset}"]')
                + f'[data-theme="{mode}"]'
            )
            matches = re.findall(
                r"^    " + re.escape(selector) + r" \{(.*?)\n    \}",
                template,
                re.M | re.S,
            )
            assert len(matches) == 1, f"Missing or duplicated palette: {preset}/{mode}"
            actual = dict(re.findall(r"--([\w-]+):\s*([^;]+);", matches[0]))
            assert {key: value.upper() for key, value in actual.items()} == expected, (
                f"Palette drift: {preset}/{mode}"
            )
            palette_count += 1

        pairs = [
            (text, background, 4.5)
            for text in ("text", "text-muted", "text-dim", "text-faint")
            for background in ("bg", "panel", "lane-fill")
        ]
        pairs += [
            ("toolbar-text", "toolbar-bg", 4.5),
            ("arrow", "bg", 3),
            ("arrow-emphasis", "bg", 3),
        ]
        for category in (
            "frontend",
            "backend",
            "database",
            "cloud",
            "security",
            "messagebus",
            "external",
        ):
            pairs += [
                (f"{category}-stroke", f"{category}-fill", 4.5),
                ("text", f"{category}-fill", 4.5),
                (f"{category}-stroke", "bg", 3),
            ]
        for foreground, background, minimum in pairs:
            ratio = contrast(expected[foreground], expected[background])
            assert ratio >= minimum, (
                f"{mode} {foreground}/{background}: {ratio:.2f} < {minimum}"
            )
            contrast_count += 1

    print_block = re.search(
        r"@media print.*?\[data-theme\]\[data-preset\].*?\{(.*?)\n      \}",
        template,
        re.S,
    )
    assert print_block, "Print palette must override preset specificity"
    printed = dict(re.findall(r"--([\w-]+):\s*([^;]+);", print_block[1]))
    expected_print = {
        key: value.upper() for key, value in snapshot["diagram"]["light"].items()
    }
    expected_print.update(bg="#FFFFFF", panel="#FFFFFF", mask="#FFFFFF", grid="TRANSPARENT")
    assert {key: value.upper() for key, value in printed.items()} == expected_print, (
        "Print palette drift"
    )

    reader = (RUNTIME / "explainer/reader.css").read_text("utf-8")
    reader_count = 0
    for line in reader.splitlines():
        if "--paper:" not in line:
            continue
        mode = (
            "dark"
            if "[data-theme=dark]" in line or ":not([data-theme])" in line
            else "light"
        )
        printing = line.startswith(":root,:root[data-style][data-theme]")
        if printing:
            mode = "light"
        expected = {
            key: snapshot["diagram"][mode][role].upper()
            for key, role in snapshot["readerMapping"].items()
        }
        if printing:
            expected.update(paper="#FFFFFF", panel="#FFFFFF", surface="#FFFFFF")
        actual = dict(re.findall(r"--([\w-]+):([^;}]+)", line))
        assert all(actual.get(key, "").upper() == value for key, value in expected.items()), (
            "Explainer palette drift"
        )
        reader_count += 1
    assert reader_count == 13, (
        f"Expected 12 explainer theme blocks and print, got {reader_count}"
    )

    print(
        f"Validated {palette_count} viewer palettes, 13 explainer palettes, "
        f"print mappings and {contrast_count} contrast pairs from the bundled snapshot."
    )


if __name__ == "__main__":
    validate()
