"""Seeded neural graph invariants and pulse sampling."""
from __future__ import annotations

import math
import unittest

from scripts.animation.neural import (NeuralConfig, NeuralGenerationError,
                                      build_neural_graph, point_along_edge,
                                      quadratic_point)
from scripts.animation.scenes.neural_network import _config


class NeuralGraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = _config()
        cls.graph = build_neural_graph(cls.config)

    def test_graph_is_deterministic(self) -> None:
        second = build_neural_graph(self.config)
        self.assertEqual(self.graph.signature(), second.signature())
        self.assertEqual(self.graph.as_dict(), second.as_dict())
        self.assertRegex(self.graph.signature(), r"^[0-9a-f]{64}$")

    def test_expected_size(self) -> None:
        self.assertEqual(len(self.graph.nodes), 46)
        self.assertEqual(len(self.graph.edges), 68)
        self.assertEqual(sum(1 for edge in self.graph.edges if edge.pulse), 14)

    def test_degrees_match_edges(self) -> None:
        minimum, maximum, total = self.graph.degree_summary()
        self.assertEqual(total, 2 * len(self.graph.edges))
        self.assertGreaterEqual(minimum, 1)
        self.assertLessEqual(maximum, self.config.max_degree)
        for node in self.graph.nodes:
            self.assertEqual(
                node.degree,
                sum(1 for edge in self.graph.edges
                    if node.index in (edge.a, edge.b)),
            )

    def test_graph_is_connected(self) -> None:
        neighbours = {node.index: set() for node in self.graph.nodes}
        for edge in self.graph.edges:
            neighbours[edge.a].add(edge.b)
            neighbours[edge.b].add(edge.a)
        seen = {0}
        stack = [0]
        while stack:
            for neighbour in neighbours[stack.pop()]:
                if neighbour not in seen:
                    seen.add(neighbour)
                    stack.append(neighbour)
        self.assertEqual(seen, set(neighbours))

    def test_nodes_stay_inside_bounds_and_out_of_keep_out(self) -> None:
        bounds = self.config.bounds
        zone = self.config.keep_out[0]
        for node in self.graph.nodes:
            self.assertTrue(bounds.contains(node.point), node.point)
            self.assertFalse(zone.contains(node.point), node.point)
            self.assertGreater(node.radius, 0)

    def test_edges_are_quadratic_and_match_nodes(self) -> None:
        nodes = {node.index: node.point for node in self.graph.nodes}
        for edge in self.graph.edges:
            start = quadratic_point(edge.path, 0.0)
            end = quadratic_point(edge.path, 1.0)
            self.assertAlmostEqual(start[0], nodes[edge.a][0], delta=0.11)
            self.assertAlmostEqual(start[1], nodes[edge.a][1], delta=0.11)
            self.assertAlmostEqual(end[0], nodes[edge.b][0], delta=0.11)
            self.assertAlmostEqual(end[1], nodes[edge.b][1], delta=0.11)
            self.assertGreater(edge.length, 0)
            self.assertTrue(math.isfinite(edge.bend))

    def test_pulse_edges_have_timing(self) -> None:
        for edge in self.graph.edges:
            if not edge.pulse:
                continue
            self.assertTrue(edge.pulse_path.startswith("M"))
            self.assertGreater(edge.pulse_duration, 0)
            self.assertLessEqual(edge.pulse_begin, 0)
            self.assertGreater(edge.pulse_radius, 0)

    def test_point_along_edge_endpoints(self) -> None:
        for edge in self.graph.edges[:8]:
            start = point_along_edge(edge, 0.0)
            end = point_along_edge(edge, 1.0)
            self.assertAlmostEqual(start[0], quadratic_point(edge.path, 0)[0], places=3)
            self.assertAlmostEqual(start[1], quadratic_point(edge.path, 0)[1], places=3)
            self.assertAlmostEqual(end[0], quadratic_point(edge.path, 1)[0], places=3)
            self.assertAlmostEqual(end[1], quadratic_point(edge.path, 1)[1], places=3)

    def test_quadratic_point_rejects_bad_paths(self) -> None:
        for value in ("", "M0 0L1 1", "M0 0Q1 1"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    quadratic_point(value, 0.5)


class NeuralConfigTests(unittest.TestCase):
    def test_rejects_invalid_configuration(self) -> None:
        cases = [
            {"root_seed": ""},
            {"node_count": 5},
            {"edge_limit": 3},
            {"max_degree": 7},
            {"cluster_count": 0},
            {"long_edges": 41},
            {"pulse_count": 100},
            {"pulse_width": 0},
            {"width": 50, "margin": 40},
        ]
        for kwargs in cases:
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    NeuralConfig(**kwargs)

    def test_rejects_bad_keep_out_type(self) -> None:
        with self.assertRaises(TypeError):
            NeuralConfig(keep_out=(object(),))

    def test_generation_guard(self) -> None:
        # A valid configuration should never raise this guard.
        self.assertIsInstance(build_neural_graph(_config()), object)
        self.assertTrue(issubclass(NeuralGenerationError, RuntimeError))


if __name__ == "__main__":
    unittest.main()
