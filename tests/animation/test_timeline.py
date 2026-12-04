"""Easing, envelopes, keyframe sampling and loop helpers."""
from __future__ import annotations

import unittest

from scripts.animation.timeline import (EASINGS, EASING_SPLINES, branch_phase,
                                        clamp01, cycle, ease, growth_envelope,
                                        loop_time, sample_keyframes,
                                        sequence_duration, smoothstep,
                                        smootherstep)


class ClampAndEasingTests(unittest.TestCase):
    def test_clamp(self) -> None:
        self.assertEqual(clamp01(-1), 0.0)
        self.assertEqual(clamp01(0.5), 0.5)
        self.assertEqual(clamp01(2), 1.0)

    def test_smoothsteps_are_pinned_and_monotonic(self) -> None:
        for function in (smoothstep, smootherstep):
            self.assertEqual(function(0), 0.0)
            self.assertEqual(function(1), 1.0)
            values = [function(index / 20) for index in range(21)]
            self.assertEqual(values, sorted(values))
            self.assertAlmostEqual(function(0.5), 0.5, places=7)

    def test_named_easings(self) -> None:
        self.assertEqual(ease(0.25, "linear"), 0.25)
        self.assertEqual(ease(0.0, "in"), 0.0)
        self.assertEqual(ease(1.0, "out"), 1.0)
        self.assertGreater(ease(0.8, "in"), ease(0.2, "in"))
        with self.assertRaises(ValueError):
            ease(0.5, "bounce")

    def test_every_easing_has_a_spline(self) -> None:
        self.assertEqual(set(EASINGS), set(EASING_SPLINES))
        for spline in EASING_SPLINES.values():
            self.assertEqual(len(spline.split()), 4)


class GrowthEnvelopeTests(unittest.TestCase):
    def test_grow_hold_retract_shape(self) -> None:
        self.assertEqual(growth_envelope(0.0), 0.0)
        self.assertEqual(growth_envelope(0.30), 1.0)
        self.assertEqual(growth_envelope(0.50), 1.0)
        self.assertEqual(growth_envelope(0.82), 1.0)
        self.assertEqual(growth_envelope(1.0), 0.0)
        self.assertGreater(growth_envelope(0.15), 0.0)
        self.assertLess(growth_envelope(0.15), 1.0)
        self.assertGreater(growth_envelope(0.90), 0.0)
        self.assertLess(growth_envelope(0.90), 1.0)

    def test_custom_spans(self) -> None:
        self.assertEqual(growth_envelope(0.0, .2, .5, .3), 0.0)
        self.assertEqual(growth_envelope(0.2, .2, .5, .3), 1.0)
        self.assertEqual(growth_envelope(0.7, .2, .5, .3), 1.0)
        self.assertEqual(growth_envelope(1.0, .2, .5, .3), 0.0)

    def test_rejects_invalid_spans(self) -> None:
        for spans in ((0, .8, .2), (.3, -.1, .8), (.3, .7, 0), (.3, .3, .3)):
            with self.subTest(spans=spans):
                with self.assertRaises(ValueError):
                    growth_envelope(0.5, *spans)


class KeyframeTests(unittest.TestCase):
    def test_samples_boundaries_and_midpoints(self) -> None:
        values = [0.0, 10.0, 20.0]
        times = [0.0, 0.5, 1.0]
        self.assertEqual(sample_keyframes(values, times, 0.0), 0.0)
        self.assertEqual(sample_keyframes(values, times, 0.25), 5.0)
        self.assertEqual(sample_keyframes(values, times, 0.5), 10.0)
        self.assertEqual(sample_keyframes(values, times, 0.75), 15.0)
        self.assertEqual(sample_keyframes(values, times, 1.0), 20.0)
        self.assertEqual(sample_keyframes(values, times, -1), 0.0)
        self.assertEqual(sample_keyframes(values, times, 2), 20.0)

    def test_rejects_bad_keyframes(self) -> None:
        for values, times in (([0.0], [0.0]), ([0.0, 1.0], [0.0]),
                              ([0.0, 1.0], [0.5, 0.5]),
                              ([0.0, 1.0], [0.6, 0.4])):
            with self.subTest(values=values, times=times):
                with self.assertRaises(ValueError):
                    sample_keyframes(values, times, 0.5)


class LoopHelpersTests(unittest.TestCase):
    def test_cycle_and_loop_time(self) -> None:
        self.assertAlmostEqual(cycle(1.5, 1.0), 0.5)
        self.assertAlmostEqual(loop_time(-0.25, 1.0), 0.75)
        self.assertAlmostEqual(loop_time(2.25, 1.0), 0.25)
        with self.assertRaises(ValueError):
            cycle(1.0, 0)

    def test_sequence_duration(self) -> None:
        self.assertEqual(sequence_duration([0, 1, 2], 12.5), 3 / 12.5)
        with self.assertRaises(ValueError):
            sequence_duration([], 0)

    def test_branch_phase_is_stable_and_bounded(self) -> None:
        first = branch_phase(7, "branch-3")
        self.assertEqual(first, branch_phase(7, "branch-3"))
        self.assertNotEqual(first, branch_phase(8, "branch-3"))
        self.assertGreaterEqual(first, 0.0)
        self.assertLess(first, 1.0)
        self.assertLessEqual(branch_phase(7, "branch-3", span=.16), .16)


if __name__ == "__main__":
    unittest.main()
