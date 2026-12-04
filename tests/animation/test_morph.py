"""Path parsing, topology compatibility and SMIL morph compilation."""
from __future__ import annotations

import unittest

from scripts.animation.morph import (PathMorphError, compatible, interpolate,
                                     interpolate_sequence, morph_animation,
                                     parse_path, path_signature,
                                     require_compatible, safe_morph_animation)

SQUARE = "M0 0L10 0L10 10L0 10Z"
SQUARE_MOVED = "M2 2L12 2L12 12L2 12Z"
CURVE = "M0 0C4 0 6 4 10 4"
CURVE_MOVED = "M0 0C5 0 7 5 12 5"


class ParsePathTests(unittest.TestCase):
    def test_parses_absolute_commands(self) -> None:
        commands = parse_path(SQUARE)
        self.assertEqual([c.command for c in commands], ["M", "L", "L", "L", "Z"])
        self.assertEqual(commands[0].values, (0.0, 0.0))
        self.assertEqual(commands[1].values, (10.0, 0.0))
        self.assertEqual(commands[4].values, ())

    def test_parses_scientific_notation(self) -> None:
        commands = parse_path("M1e2 -2.5e-1L.5 3")
        self.assertEqual(commands[0].values, (100.0, -0.25))
        self.assertEqual(commands[1].values, (0.5, 3.0))

    def test_rejects_empty_and_non_moveto(self) -> None:
        for value in ("", "   ", "L0 0", "10 10"):
            with self.subTest(value=value):
                with self.assertRaises(PathMorphError):
                    parse_path(value)

    def test_rejects_relative_and_arc_commands(self) -> None:
        for value in ("m0 0l10 0", "M0 0A5 5 0 0 1 10 10", "M0 0H10", "M0 0V10"):
            with self.subTest(value=value):
                with self.assertRaises(PathMorphError):
                    parse_path(value)

    def test_rejects_implicit_repeated_coordinates(self) -> None:
        with self.assertRaises(PathMorphError):
            parse_path("M0 0L1 1 2 2")

    def test_rejects_wrong_arity_and_trailing_text(self) -> None:
        for value in ("M0", "M0 0L1", "M0 0L1 1 2", "M0 0Z1 2", "M0 0L1 1oops"):
            with self.subTest(value=value):
                with self.assertRaises(PathMorphError):
                    parse_path(value)

    def test_rejects_non_finite_numbers(self) -> None:
        with self.assertRaises(PathMorphError):
            parse_path("M0 0L1e999 0")

    def test_signature_is_topology_only(self) -> None:
        self.assertEqual(path_signature(SQUARE), path_signature(SQUARE_MOVED))
        self.assertNotEqual(path_signature(SQUARE), path_signature(CURVE))


class CompatibilityTests(unittest.TestCase):
    def test_compatible_and_incompatible(self) -> None:
        self.assertTrue(compatible(SQUARE, SQUARE_MOVED))
        self.assertTrue(compatible(CURVE, CURVE_MOVED))
        self.assertFalse(compatible(SQUARE, CURVE))
        self.assertFalse(compatible(SQUARE, "not a path"))

    def test_require_compatible_raises(self) -> None:
        require_compatible([SQUARE, SQUARE_MOVED])
        with self.assertRaises(PathMorphError):
            require_compatible([SQUARE, CURVE])

    def test_single_path_is_trivially_compatible(self) -> None:
        require_compatible([SQUARE])
        require_compatible([])


class InterpolationTests(unittest.TestCase):
    def test_midpoint(self) -> None:
        result = interpolate(SQUARE, SQUARE_MOVED, 0.5)
        self.assertEqual(result, "M1 1L11 1L11 11L1 11Z")

    def test_endpoints_are_exact(self) -> None:
        self.assertEqual(interpolate(SQUARE, SQUARE_MOVED, 0), SQUARE)
        self.assertEqual(interpolate(SQUARE, SQUARE_MOVED, 1), SQUARE_MOVED)
        self.assertEqual(interpolate(SQUARE, SQUARE_MOVED, -1), SQUARE)
        self.assertEqual(interpolate(SQUARE, SQUARE_MOVED, 2), SQUARE_MOVED)

    def test_incompatible_interpolation_raises(self) -> None:
        with self.assertRaises(PathMorphError):
            interpolate(SQUARE, CURVE, 0.5)

    def test_sequence_sampling(self) -> None:
        paths = [SQUARE, SQUARE_MOVED, "M4 4L14 4L14 14L4 14Z"]
        times = [0.0, 0.5, 1.0]
        self.assertEqual(interpolate_sequence(paths, times, 0.0), paths[0])
        self.assertEqual(interpolate_sequence(paths, times, 1.0), paths[2])
        self.assertEqual(interpolate_sequence(paths, times, 0.5), paths[1])
        self.assertEqual(interpolate_sequence(paths, times, 0.25),
                         interpolate(paths[0], paths[1], 0.5))

    def test_sequence_rejects_bad_input(self) -> None:
        with self.assertRaises(PathMorphError):
            interpolate_sequence([SQUARE], [0.0], 0.5)
        with self.assertRaises(PathMorphError):
            interpolate_sequence([SQUARE, CURVE], [0.0, 1.0], 0.5)
        with self.assertRaises(PathMorphError):
            interpolate_sequence([SQUARE, SQUARE_MOVED], [0.0], 0.5)


class MorphAnimationTests(unittest.TestCase):
    def test_emits_smil_attributes(self) -> None:
        result = morph_animation([SQUARE, SQUARE_MOVED],
                                 duration=6.4, key_times=[0.0, 1.0])
        self.assertIn('attributeName="d"', result)
        self.assertIn(f'values="{SQUARE};{SQUARE_MOVED}"', result)
        self.assertIn('keyTimes="0;1"', result)
        self.assertIn('calcMode="spline"', result)
        self.assertIn('keySplines=".42 0 .58 1"', result)
        self.assertIn('dur="6.4s"', result)
        self.assertIn('repeatCount="indefinite"', result)

    def test_rejects_bad_key_times(self) -> None:
        for times in ([0.0], [0.5, 0.4], [-0.1, 1.0], [0.0, 1.1]):
            with self.subTest(times=times):
                with self.assertRaises(PathMorphError):
                    morph_animation([SQUARE, SQUARE_MOVED], 1.0, key_times=times)

    def test_rejects_unknown_easing(self) -> None:
        with self.assertRaises(PathMorphError):
            morph_animation([SQUARE, SQUARE_MOVED], 1.0, easing="bounce")

    def test_safe_wrapper_returns_none(self) -> None:
        self.assertIsNone(safe_morph_animation([SQUARE, CURVE], 1.0))
        self.assertIsNotNone(safe_morph_animation([SQUARE, SQUARE_MOVED], 1.0))


if __name__ == "__main__":
    unittest.main()
