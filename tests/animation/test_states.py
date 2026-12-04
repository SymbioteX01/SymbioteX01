"""Fixed-topology branch states, resampling and sway contracts."""
from __future__ import annotations

import math
import unittest

from scripts.animation.config import preview_config
from scripts.animation.morph import parse_path, path_signature
from scripts.animation.states import (branch_fraction, compact_ribbon,
                                      compact_vein, deform_spine, fixed_state,
                                      resample_spine, sampled_states,
                                      state_lengths)
from scripts.animation.tendril import build_tendril_tree


class StateFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        tree = build_tendril_tree(preview_config())
        cls.node = max(tree.nodes(), key=lambda node: len(node.spine))


class ResampleTests(StateFixture):
    def test_count_and_endpoints(self) -> None:
        resampled = resample_spine(self.node.spine, 12)
        self.assertEqual(len(resampled), 12)
        self.assertEqual(resampled[0], self.node.spine[0])
        self.assertEqual(resampled[-1], self.node.spine[-1])

    def test_rejects_too_few_samples(self) -> None:
        with self.assertRaises(ValueError):
            resample_spine(self.node.spine, 1)

    def test_degenerate_spine_is_stable(self) -> None:
        self.assertEqual(resample_spine([(4.0, 5.0)], 4), ((4.0, 5.0),) * 4)
        self.assertEqual(resample_spine([(4.0, 5.0), (4.0, 5.0)], 3),
                         ((4.0, 5.0),) * 3)


class DeformTests(StateFixture):
    def test_preserves_count_and_endpoints(self) -> None:
        spine = resample_spine(self.node.spine, 16)
        deformed = deform_spine(spine, 5.0, 0.3)
        self.assertEqual(len(deformed), len(spine))
        self.assertEqual(deformed[0], spine[0])
        self.assertEqual(deformed[-1], spine[-1])
        self.assertNotEqual(deformed[8], spine[8])

    def test_zero_amount_is_identity(self) -> None:
        spine = resample_spine(self.node.spine, 16)
        self.assertEqual(deform_spine(spine, 0.0, 0.3), spine)

    def test_is_deterministic(self) -> None:
        spine = resample_spine(self.node.spine, 16)
        self.assertEqual(deform_spine(spine, 4.0, 0.4),
                         deform_spine(spine, 4.0, 0.4))


class CompactPathTests(StateFixture):
    def test_paths_are_absolute_and_parseable(self) -> None:
        state = fixed_state(self.node, 1.0, 12)
        for value in (state.ribbon, state.vein):
            commands = parse_path(value)
            self.assertEqual(commands[0].command, "M")
            self.assertTrue(all(command.command in "MCZ" for command in commands))

    def test_fixed_state_keeps_one_topology(self) -> None:
        signatures = set()
        for fraction in (0.0, 0.25, 0.5, 0.75, 1.0):
            state = fixed_state(self.node, fraction, 14)
            signatures.add((path_signature(state.ribbon), path_signature(state.vein)))
        self.assertEqual(len(signatures), 1)

    def test_widths_and_spine_lengths(self) -> None:
        state = fixed_state(self.node, 1.0, 14)
        self.assertEqual(len(state.widths), 14)
        self.assertEqual(len(state.spine), 14)
        self.assertGreater(state.widths[0], state.widths[-1])
        self.assertAlmostEqual(state.fraction, 1.0)
        self.assertGreater(sum(state.widths), 0)

    def test_zero_fraction_is_a_point(self) -> None:
        state = fixed_state(self.node, 0.0, 10)
        self.assertTrue(all(point == state.spine[0] for point in state.spine))
        parse_path(state.ribbon)
        parse_path(state.vein)

    def test_compact_helpers_match_state_output(self) -> None:
        state = fixed_state(self.node, 0.6, 12)
        self.assertEqual(state.ribbon, compact_ribbon(state.spine, state.widths))
        self.assertEqual(state.vein, compact_vein(state.spine))

    def test_state_lengths_are_finite_and_ordered(self) -> None:
        states = [fixed_state(self.node, fraction, 12)
                  for fraction in (0.2, 0.6, 1.0)]
        lengths = state_lengths(states)
        self.assertTrue(all(math.isfinite(value) for value in lengths))
        self.assertLess(lengths[0], lengths[2])


class BranchFractionTests(unittest.TestCase):
    def test_range_and_depth_decay(self) -> None:
        shallow = branch_fraction(0.5, 0.0, 0)
        deep = branch_fraction(0.5, 0.0, 3)
        self.assertEqual(shallow, 1.0)
        self.assertAlmostEqual(deep, 0.92 ** 3)
        self.assertGreaterEqual(branch_fraction(0.0, 0.0, 0), 0.0)
        self.assertLessEqual(branch_fraction(0.5, 0.0, 0), 1.0)

    def test_offset_wraps(self) -> None:
        self.assertAlmostEqual(branch_fraction(0.0, 0.5, 0),
                               branch_fraction(0.5, 0.0, 0))

    def test_sampled_states_are_deterministic(self) -> None:
        tree = build_tendril_tree(preview_config())
        node = tree.nodes()[0]
        first = sampled_states(node, [0.0, 0.25, 0.5], 0.1, 10)
        second = sampled_states(node, [0.0, 0.25, 0.5], 0.1, 10)
        self.assertEqual([state.ribbon for state in first],
                         [state.ribbon for state in second])
        self.assertEqual(len(first), 3)


if __name__ == "__main__":
    unittest.main()
