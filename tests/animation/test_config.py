"""Bounds, keep-out, taper and tendril configuration tests."""
from __future__ import annotations

import math
import unittest

from scripts.animation.config import (Bounds, KeepOut, Taper, TendrilConfig,
                                      preview_config)


class BoundsTests(unittest.TestCase):
    def test_properties(self) -> None:
        bounds = Bounds(100, 80, 10)
        self.assertEqual((bounds.min_x, bounds.min_y), (10, 10))
        self.assertEqual((bounds.max_x, bounds.max_y), (90, 70))

    def test_contains_and_clamp(self) -> None:
        bounds = Bounds(100, 80, 10)
        self.assertTrue(bounds.contains((50, 40)))
        self.assertFalse(bounds.contains((5, 40)))
        self.assertEqual(bounds.clamp((-5, 200)), (10, 70))
        self.assertEqual(bounds.clamp((50, 40), margin=100), (50, 40))

    def test_rejects_invalid_dimensions(self) -> None:
        for width, height, padding in (
            (0, 100, 10),
            (100, 0, 10),
            (-1, 100, 10),
            (100, 80, -1),
            (20, 20, 10),
        ):
            with self.subTest(width=width, height=height, padding=padding):
                with self.assertRaises(ValueError):
                    Bounds(width, height, padding)

    def test_rejects_non_finite_values(self) -> None:
        with self.assertRaises(ValueError):
            Bounds(math.nan, 100, 10)
        with self.assertRaises(ValueError):
            Bounds(100, math.inf, 10)


class KeepOutTests(unittest.TestCase):
    def test_circle_contains_and_intersects(self) -> None:
        zone = KeepOut.circle(50, 50, 10)
        self.assertTrue(zone.contains((50, 60)))
        self.assertFalse(zone.contains((50, 61)))
        self.assertTrue(zone.intersects_segment((0, 50), (100, 50)))
        self.assertFalse(zone.intersects_segment((0, 0), (0, 100)))

    def test_rect_contains_and_intersects(self) -> None:
        zone = KeepOut.rect(20, 20, 40, 30)
        self.assertTrue(zone.contains((20, 20)))
        self.assertFalse(zone.contains((19, 20)))
        self.assertTrue(zone.intersects_segment((0, 35), (100, 35)))
        self.assertFalse(zone.intersects_segment((0, 0), (10, 10)))
        self.assertTrue(zone.intersects_segment((25, 25), (30, 30)))

    def test_margin_expands_the_zone(self) -> None:
        zone = KeepOut.circle(50, 50, 10, margin=5)
        self.assertTrue(zone.contains((50, 65)))
        self.assertFalse(zone.contains((50, 66)))

    def test_rejects_invalid_zones(self) -> None:
        with self.assertRaises(ValueError):
            KeepOut(kind="triangle", x=0, y=0)
        with self.assertRaises(ValueError):
            KeepOut.circle(0, 0, 0)
        with self.assertRaises(ValueError):
            KeepOut.rect(0, 0, 0, 10)
        with self.assertRaises(ValueError):
            KeepOut.circle(0, 0, 10, margin=-1)

    def test_rejects_non_finite_zones(self) -> None:
        with self.assertRaises(ValueError):
            KeepOut.circle(math.nan, 0, 10)
        with self.assertRaises(ValueError):
            KeepOut.rect(0, 0, math.inf, 10)


class TaperTests(unittest.TestCase):
    def test_taper_is_immutable_and_valid(self) -> None:
        taper = Taper(0.7, 1.7, 0.18)
        self.assertEqual(taper.tip_width, 0.7)
        with self.assertRaises(ValueError):
            Taper(0, 1.7, 0.18)
        with self.assertRaises(ValueError):
            Taper(0.7, 0, 0.18)
        with self.assertRaises(ValueError):
            Taper(0.7, 1.7, -0.1)

    def test_config_exposes_matching_taper(self) -> None:
        config = TendrilConfig(tip_width=1.2, taper_bias=2.1, belly=0.3)
        self.assertEqual(config.taper, Taper(1.2, 2.1, 0.3))


class TendrilConfigTests(unittest.TestCase):
    def test_default_is_valid(self) -> None:
        config = TendrilConfig()
        self.assertEqual(config.depth, 3)
        self.assertIsInstance(config.keep_out, tuple)
        self.assertEqual(config.taper, Taper(config.tip_width,
                                             config.taper_bias,
                                             config.belly))

    def test_preview_config_is_valid(self) -> None:
        config = preview_config()
        self.assertEqual(config.bounds.width, 600)
        self.assertEqual(config.bounds.height, 360)
        self.assertEqual(config.depth, 4)
        self.assertEqual(config.max_branches, 52)
        self.assertEqual(len(config.keep_out), 1)
        self.assertEqual(config.keep_out[0].kind, "circle")

    def test_keep_out_is_normalised_to_a_tuple(self) -> None:
        config = TendrilConfig(keep_out=[KeepOut.circle(10, 10, 5)])
        self.assertIsInstance(config.keep_out, tuple)

    def test_rejects_bad_depth(self) -> None:
        with self.assertRaises(ValueError):
            TendrilConfig(depth=6)
        with self.assertRaises(ValueError):
            TendrilConfig(depth=-1)

    def test_rejects_bad_children(self) -> None:
        with self.assertRaises(ValueError):
            TendrilConfig(children_min=3, children_max=2)
        with self.assertRaises(ValueError):
            TendrilConfig(children_max=5)

    def test_rejects_bad_widths(self) -> None:
        with self.assertRaises(ValueError):
            TendrilConfig(base_width=10, tip_width=20)
        with self.assertRaises(ValueError):
            TendrilConfig(base_width=10, tip_width=0)

    def test_rejects_bad_branch_angles(self) -> None:
        with self.assertRaises(ValueError):
            TendrilConfig(branch_angle_min=2.0, branch_angle_max=1.0)
        with self.assertRaises(ValueError):
            TendrilConfig(branch_angle_max=4.0)

    def test_rejects_bad_growth(self) -> None:
        with self.assertRaises(ValueError):
            TendrilConfig(growth_duration=0.0)
        with self.assertRaises(ValueError):
            TendrilConfig(growth_decay=0.0)
        with self.assertRaises(ValueError):
            TendrilConfig(growth_jitter=0.2)

    def test_rejects_bad_limits(self) -> None:
        with self.assertRaises(ValueError):
            TendrilConfig(max_branches=0)
        with self.assertRaises(ValueError):
            TendrilConfig(max_points=2)
        with self.assertRaises(ValueError):
            TendrilConfig(max_attempts=0)

    def test_rejects_origin_outside_bounds(self) -> None:
        with self.assertRaises(ValueError):
            TendrilConfig(bounds=Bounds(100, 100, 10), origin=(95, 95),
                          safe_margin=10)

    def test_rejects_non_keep_out_entries(self) -> None:
        with self.assertRaises(TypeError):
            TendrilConfig(keep_out=(object(),))


if __name__ == "__main__":
    unittest.main()
