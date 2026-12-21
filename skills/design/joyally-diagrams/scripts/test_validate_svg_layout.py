#!/usr/bin/env python3
"""Regression tests for deterministic SVG connector and divider geometry."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_svg_layout.py")


def svg(*, shaft_end: int = 290, approach_y: int = 130, penultimate_y: int = 130, arrow_y: int = 130, arrow_fill: str = "#468b84", divider_y: int = 250) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 300">
  <rect x="10" y="100" width="100" height="60" data-layout-node="source"/>
  <rect x="330" y="100" width="100" height="60" data-layout-node="target"/>
  <rect x="10" y="{divider_y}" width="420" height="1" data-layout-divider="footer-divider"/>
  <path d="M 120 130 L 270 {approach_y} L 280 {penultimate_y} L {shaft_end} 130" stroke="#468b84" stroke-width="4" stroke-linecap="butt"
    data-layout-edge="source-target" data-from="source" data-to="target" data-flow="right"/>
  <path d="M 290 {arrow_y - 8} L 300 {arrow_y} L 290 {arrow_y + 8} Z" fill="{arrow_fill}"
    data-arrow-for="source-target"/>
</svg>"""


class ValidateSvgLayoutTests(unittest.TestCase):
    def run_case(self, source: str, *extra_args: str) -> tuple[int, dict[str, object]]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "diagram.svg"
            path.write_text(source, encoding="utf-8")
            result = subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    str(path),
                    "--edge-clearance",
                    "0",
                    "--divider-node-clearance",
                    "16",
                    *extra_args,
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            return result.returncode, json.loads(result.stdout)

    def assert_error(self, report: dict[str, object], expected: str) -> None:
        errors = report["errors"]
        self.assertIn(expected, {error["type"] for error in errors})

    def test_valid_arrow_join_and_divider_clearance(self) -> None:
        code, report = self.run_case(svg())
        self.assertEqual(0, code, report)

    def test_arrow_shaft_overlap_is_rejected(self) -> None:
        code, report = self.run_case(svg(shaft_end=300))
        self.assertEqual(1, code)
        self.assert_error(report, "arrow-shaft-overlap")

    def test_arrow_centerline_misalignment_is_rejected(self) -> None:
        code, report = self.run_case(svg(arrow_y=136))
        self.assertEqual(1, code)
        self.assert_error(report, "arrow-shaft-misaligned")

    def test_arrow_terminal_tangent_misalignment_is_rejected(self) -> None:
        code, report = self.run_case(svg(penultimate_y=120))
        self.assertEqual(1, code)
        self.assert_error(report, "arrow-tangent-misaligned")

    def test_arrow_hidden_kink_before_short_tail_is_rejected(self) -> None:
        code, report = self.run_case(svg(approach_y=120))
        self.assertEqual(1, code)
        self.assert_error(report, "arrow-tangent-misaligned")

    def test_orthogonal_elbow_with_long_straight_tail_is_valid(self) -> None:
        source = svg().replace(
            'M 120 130 L 270 130 L 280 130 L 290 130',
            'M 120 130 H 170 V 65 H 220 V 130 H 290',
        )
        code, report = self.run_case(source)
        self.assertEqual(0, code, report)

    def test_arrow_color_mismatch_is_rejected(self) -> None:
        code, report = self.run_case(svg(arrow_fill="#ad6a61"))
        self.assertEqual(1, code)
        self.assert_error(report, "arrow-color-mismatch")

    def test_divider_crossing_node_is_rejected(self) -> None:
        code, report = self.run_case(svg(divider_y=155))
        self.assertEqual(1, code)
        self.assert_error(report, "divider-node-clearance")

    def test_untracked_fanout_rail_and_arrowhead_are_rejected(self) -> None:
        source = svg().replace(
            "</svg>",
            '<path d="M 260 180 V 220 H 300" stroke="#468b84" fill="none"/>'
            '<path d="M 300 212 L 312 220 L 300 228 Z" fill="#468b84"/>'
            "</svg>",
        )
        code, report = self.run_case(source)
        self.assertEqual(1, code)
        self.assert_error(report, "untracked-path")

    def test_untracked_path_inherits_visible_parent_stroke(self) -> None:
        source = svg().replace(
            "</svg>",
            '<g stroke="#468b84" fill="none"><path d="M 260 180 V 220 H 300"/></g>'
            "</svg>",
        )
        code, report = self.run_case(source)
        self.assertEqual(1, code)
        self.assert_error(report, "untracked-path")

    def test_parent_fill_none_does_not_create_false_positive(self) -> None:
        source = svg().replace(
            "</svg>",
            '<g fill="none"><path d="M 260 180 V 220 H 300"/></g>'
            "</svg>",
        )
        code, report = self.run_case(source)
        self.assertEqual(0, code, report)

    def test_percentage_opacity_and_hidden_parent(self) -> None:
        source = svg().replace(
            "</svg>",
            '<g opacity="50%"><path d="M 260 180 H 300" stroke="#468b84" fill="none"/></g>'
            "</svg>",
        )
        code, report = self.run_case(source)
        self.assertEqual(1, code)
        self.assert_error(report, "untracked-path")
        hidden = source.replace('opacity="50%"', 'display="none"')
        code, report = self.run_case(hidden)
        self.assertEqual(0, code, report)

    def test_short_terminal_shaft_is_rejected(self) -> None:
        source = svg().replace(
            'M 120 130 L 270 130 L 280 130 L 290 130',
            'M 120 120 H 288 V 130 H 290',
        )
        code, report = self.run_case(source)
        self.assertEqual(1, code)
        self.assert_error(report, "short-terminal-shaft")

    def test_declared_decorative_path_is_allowed(self) -> None:
        source = svg().replace(
            "</svg>",
            '<path d="M 15 280 H 450" stroke="#dddddd" data-layout-decorative="footer-rule"/>'
            "</svg>",
        )
        code, report = self.run_case(source)
        self.assertEqual(0, code, report)

    def test_connector_crossing_another_card_is_rejected(self) -> None:
        source = svg().replace(
            '<rect x="330" y="100" width="100" height="60" data-layout-node="target"/>',
            '<rect x="330" y="100" width="100" height="60" data-layout-node="target"/>'
            '<rect x="200" y="110" width="42" height="40" data-layout-node="unrelated"/>',
        )
        code, report = self.run_case(source)
        self.assertEqual(1, code)
        self.assert_error(report, "edge-node-clearance")

    def test_connectors_cannot_share_an_unmarked_rail(self) -> None:
        source = svg().replace(
            "</svg>",
            '<rect x="330" y="190" width="100" height="60" data-layout-node="target-2"/>'
            '<path d="M 120 130 H 210 V 220 H 290" stroke="#ad6a61" stroke-width="4" '
            'data-layout-edge="source-target-2" data-from="source" data-to="target-2" data-flow="right"/>'
            '<path d="M 290 212 L 300 220 L 290 228 Z" fill="#ad6a61" data-arrow-for="source-target-2"/>'
            "</svg>",
        ).replace(
            'M 120 130 L 270 130 L 280 130 L 290 130',
            'M 120 130 H 210 V 130 H 290',
        )
        code, report = self.run_case(source)
        self.assertEqual(1, code)
        self.assert_error(report, "edge-segment-overlap")

    def test_parallel_connector_runs_need_separate_channels(self) -> None:
        source = svg().replace(
            "</svg>",
            '<rect x="330" y="190" width="100" height="60" data-layout-node="target-2"/>'
            '<path d="M 120 145 H 290 V 220" stroke="#ad6a61" stroke-width="4" '
            'data-layout-edge="source-target-2" data-from="source" data-to="target-2" data-flow="right"/>'
            '<path d="M 290 212 L 300 220 L 290 228 Z" fill="#ad6a61" data-arrow-for="source-target-2"/>'
            "</svg>",
        )
        code, report = self.run_case(source, "--connector-clearance", "20")
        self.assertEqual(1, code)
        self.assert_error(report, "edge-edge-clearance")

    def test_unrelated_connectors_cannot_cross(self) -> None:
        source = svg().replace(
            "</svg>",
            '<rect x="210" y="10" width="60" height="50" data-layout-node="source-2"/>'
            '<rect x="210" y="220" width="60" height="50" data-layout-node="target-2"/>'
            '<path d="M 240 68 V 202" stroke="#ad6a61" stroke-width="4" '
            'data-layout-edge="source-2-target-2" data-from="source-2" data-to="target-2" data-flow="down"/>'
            '<path d="M 232 202 L 240 212 L 248 202 Z" fill="#ad6a61" data-arrow-for="source-2-target-2"/>'
            "</svg>",
        )
        code, report = self.run_case(source)
        self.assertEqual(1, code)
        self.assert_error(report, "edge-crossing")

    def test_explicit_shared_routing_lane_is_allowed(self) -> None:
        source = svg().replace(
            'data-layout-edge="source-target"',
            'data-layout-edge="source-target" data-routing-share="fanout-a"',
        ).replace(
            "</svg>",
            '<rect x="330" y="190" width="100" height="40" data-layout-node="target-2"/>'
            '<path d="M 120 130 H 210 V 210 H 290" stroke="#ad6a61" stroke-width="4" '
            'data-layout-edge="source-target-2" data-routing-share="fanout-a" data-from="source" data-to="target-2" data-flow="right"/>'
            '<path d="M 290 202 L 300 210 L 290 218 Z" fill="#ad6a61" data-arrow-for="source-target-2"/>'
            "</svg>",
        ).replace(
            'M 120 130 L 270 130 L 280 130 L 290 130',
            'M 120 130 H 210 V 130 H 290',
        )
        code, report = self.run_case(source)
        self.assertEqual(0, code, report)


if __name__ == "__main__":
    unittest.main()
