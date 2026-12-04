"""Recursive tendril geometry, growth, taper and bounds tests."""
from __future__ import annotations

import math
import re
import unittest
from dataclasses import replace

from scripts.animation.config import KeepOut, preview_config
from scripts.animation.tendril import (TendrilGenerationError, TendrilState,
                                       build_tendril_tree)
from scripts.build.geometry import ribbon_polygon, width_profile

_ALLOWED_PATH = re.compile(r"^[MmCcZz0-9eE+\-.,\s]+$")


def _point_segment_distance(point: tuple[float, float],
                            start: tuple[float, float],
                            end: tuple[float, float]) -> float:
    px, py = point
    ax, ay = start
    bx, by = end
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


class TendrilTreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = preview_config()
        cls.tree = build_tendril_tree(cls.config)
        cls.nodes = cls.tree.nodes()

    def test_double_build_is_deterministic(self) -> None:
        second = build_tendril_tree(self.config)
        self.assertEqual(self.tree.signature(), second.signature())
        self.assertEqual(self.tree.as_dict(), second.as_dict())
        self.assertRegex(self.tree.signature(), r"^[0-9a-f]{64}$")

    def test_known_signature(self) -> None:
        self.assertEqual(
            self.tree.signature(),
            "06bbae91d5d86132544cb75f7748be33dfa714bf0b02ff076944c8c18dc6d975",
        )

    def test_branch_limit_is_enforced(self) -> None:
        self.assertGreater(len(self.nodes), 10)
        self.assertLessEqual(self.tree.stats.branches, self.config.max_branches)
        self.assertEqual(self.tree.stats.branches, len(self.nodes))

    def test_point_limit_is_enforced(self) -> None:
        self.assertLessEqual(self.tree.stats.points, self.config.max_points)
        self.assertEqual(self.tree.stats.points,
                         sum(len(node.spine) for node in self.nodes))

    def test_depth_limit_is_enforced(self) -> None:
        self.assertLessEqual(self.tree.stats.max_depth, self.config.depth)
        self.assertEqual(self.tree.stats.max_depth,
                         max(node.depth for node in self.nodes))
        self.assertEqual(self.tree.root.depth, 0)

    def test_stats_match_geometry(self) -> None:
        self.assertAlmostEqual(
            self.tree.stats.total_length,
            sum(node.length for node in self.nodes),
            places=6,
        )
        self.assertEqual(self.tree.stats.rejected_attempts, 0)
        self.assertGreaterEqual(self.tree.stats.truncated_branches, 0)
        self.assertRegex(self.tree.stats.seed_digest, r"^[0-9a-f]{12}$")

    def test_geometry_stays_within_bounds(self) -> None:
        for node in self.nodes:
            for point, width in zip(node.spine, node.widths):
                self.assertTrue(
                    self.config.bounds.contains(
                        point, width * 0.5 + self.config.safe_margin
                    ),
                    f"spine leaves bounds: {node.path}",
                )
            for point in ribbon_polygon(node.spine, node.widths):
                self.assertTrue(
                    self.config.bounds.contains(point, self.config.safe_margin),
                    f"ribbon leaves bounds: {node.path}",
                )

    def test_keep_out_is_respected(self) -> None:
        self.assertTrue(self.config.keep_out)
        for node in self.nodes:
            polygon = ribbon_polygon(node.spine, node.widths)
            for zone in self.config.keep_out:
                for point, width in zip(node.spine, node.widths):
                    self.assertFalse(zone.contains(point, width * 0.5),
                                     f"spine enters keep-out: {node.path}")
                for index, (start, end) in enumerate(
                    zip(node.spine, node.spine[1:])
                ):
                    self.assertFalse(
                        zone.intersects_segment(
                            start, end,
                            max(node.widths[index],
                                node.widths[index + 1]) * 0.5,
                        ),
                        f"spine segment enters keep-out: {node.path}",
                    )
                for point in polygon:
                    self.assertFalse(zone.contains(point),
                                     f"ribbon enters keep-out: {node.path}")
                for start, end in zip(polygon, polygon[1:] + polygon[:1]):
                    self.assertFalse(zone.intersects_segment(start, end),
                                     f"ribbon edge enters keep-out: {node.path}")

    def test_paths_are_well_formed(self) -> None:
        for node in self.nodes:
            self.assertTrue(node.ribbon.startswith("M"), node.path)
            self.assertTrue(node.ribbon.rstrip().endswith("Z"), node.path)
            self.assertTrue(node.vein.startswith("M"), node.path)
            self.assertFalse(node.vein.rstrip().endswith("Z"), node.path)
            for path in (node.ribbon, node.vein):
                self.assertRegex(path, _ALLOWED_PATH, node.path)
                self.assertNotIn("nan", path.lower(), node.path)
                self.assertNotIn("inf", path.lower(), node.path)

    def test_taper_narrows_smoothly_to_tip(self) -> None:
        for node in self.nodes:
            self.assertEqual(len(node.widths), len(node.spine), node.path)
            self.assertTrue(all(width > 0 for width in node.widths), node.path)
            self.assertTrue(
                all(later <= earlier + 1e-9
                    for earlier, later in zip(node.widths, node.widths[1:])),
                node.path,
            )
            self.assertGreater(node.widths[0], node.widths[-1], node.path)
            self.assertAlmostEqual(node.widths[-1], self.config.tip_width,
                                   places=12)

    def test_partial_state_uses_owning_taper(self) -> None:
        config = replace(self.config, tip_width=2.4, taper_bias=2.2,
                         belly=0.35)
        tree = build_tendril_tree(config)
        state = tree.root.state(0.3)
        self.assertIsNotNone(state)
        assert state is not None
        self.assertLess(state.growth, 1.0)
        expected = width_profile(
            len(state.spine),
            tree.root.base_width,
            config.tip_width,
            config.taper_bias,
            config.belly,
        )
        for actual, wanted in zip(state.widths, expected):
            self.assertAlmostEqual(actual, wanted, places=12)
        self.assertAlmostEqual(state.widths[-1], config.tip_width, places=12)
        self.assertNotAlmostEqual(state.widths[-1],
                                  self.config.tip_width, places=6)
        self.assertEqual(tree.root.taper, config.taper)

    def test_growth_states_are_monotonic(self) -> None:
        previous: dict[str, TendrilState] = {}
        for step in range(11):
            time = step / 10
            current = {state.path: state for state in self.tree.states(time)}
            for path, state in current.items():
                if path in previous:
                    earlier = previous[path]
                    self.assertGreaterEqual(state.growth + 1e-9,
                                            earlier.growth, path)
                    self.assertGreaterEqual(state.length + 1e-6,
                                            earlier.length, path)
            previous = current
        self.assertEqual(self.tree.states(0.0), ())
        full = self.tree.states(1.0)
        self.assertEqual(len(full), len(self.nodes))
        self.assertTrue(all(state.growth == 1.0 for state in full))

    def test_retraction_reverses_growth(self) -> None:
        early = {state.path: state for state in self.tree.states(0.55)}
        late = {state.path: state for state in self.tree.states(0.75)}
        for path, state in early.items():
            if path in late:
                self.assertGreaterEqual(late[path].length + 1e-6,
                                        state.length, path)
        again = {state.path: state for state in self.tree.states(0.55)}
        self.assertEqual(early, again)

    def test_children_attach_to_parent_spine(self) -> None:
        for parent in self.nodes:
            for child in parent.children:
                distance = min(
                    _point_segment_distance(child.spine[0], start, end)
                    for start, end in zip(parent.spine, parent.spine[1:])
                )
                self.assertLessEqual(distance, 1e-6, child.path)
                self.assertEqual(child.depth, parent.depth + 1)
                self.assertGreater(child.attach_fraction, 0.0)
                self.assertLessEqual(child.attach_fraction, 1.0)
                self.assertLessEqual(child.base_width,
                                     parent.base_width + 1e-9, child.path)
                self.assertLessEqual(child.length,
                                     parent.length + 1e-6, child.path)

    def test_growth_windows_are_ordered(self) -> None:
        self.assertEqual(self.tree.root.growth_start, 0.0)
        self.assertEqual(self.tree.root.attach_fraction, 0.0)
        for parent in self.nodes:
            for child in parent.children:
                self.assertGreaterEqual(child.growth_start,
                                        parent.growth_start - 1e-9,
                                        child.path)
                self.assertGreater(child.growth_end, child.growth_start,
                                   child.path)
                self.assertLessEqual(child.growth_end, 1.0, child.path)

    def test_state_depth_matches_node(self) -> None:
        depths = {node.path: node.depth for node in self.nodes}
        for state in self.tree.states(1.0):
            self.assertEqual(state.depth, depths[state.path])

    def test_paths_are_unique(self) -> None:
        paths = [node.path for node in self.nodes]
        self.assertEqual(len(paths), len(set(paths)))

    def test_zero_depth_is_a_single_tendril(self) -> None:
        tree = build_tendril_tree(replace(self.config, depth=0))
        self.assertEqual(tree.stats.branches, 1)
        self.assertEqual(tree.stats.max_depth, 0)
        self.assertEqual(tree.root.children, [])

    def test_branch_limit_one_is_a_single_tendril(self) -> None:
        tree = build_tendril_tree(replace(self.config, max_branches=1))
        self.assertEqual(tree.stats.branches, 1)
        self.assertEqual(tree.root.children, [])

    def test_keep_out_covering_origin_raises(self) -> None:
        origin = self.config.origin
        config = replace(
            self.config,
            keep_out=(KeepOut.circle(origin[0], origin[1], 80, margin=5),),
        )
        with self.assertRaises(TendrilGenerationError):
            build_tendril_tree(config)


if __name__ == "__main__":
    unittest.main()
