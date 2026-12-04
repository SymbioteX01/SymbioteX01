"""Deterministic still-preview structure tests."""
from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET

from scripts.animation.preview import build_preview
from scripts.animation.validate import validate_path_data


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


class PreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.build = build_preview()
        cls.root = ET.fromstring(cls.build.svg)

    def test_preview_is_deterministic(self) -> None:
        self.assertEqual(self.build.svg, build_preview().svg)

    def test_svg_structure(self) -> None:
        self.assertEqual(_local_name(self.root.tag), "svg")
        self.assertEqual(self.root.get("width"), str(self.build.width))
        self.assertEqual(self.root.get("height"), str(self.build.height))
        self.assertEqual(self.root.get("viewBox"),
                         f"0 0 {self.build.width} {self.build.height}")
        self.assertEqual(self.root.get("role"), "img")
        self.assertEqual(self.root.get("data-phase"), "2B")
        children = list(self.root)
        titles = [child for child in children if _local_name(child.tag) == "title"]
        descs = [child for child in children if _local_name(child.tag) == "desc"]
        self.assertEqual(len(titles), 1)
        self.assertEqual(len(descs), 1)
        self.assertTrue((titles[0].text or "").strip())
        self.assertTrue((descs[0].text or "").strip())

    def test_preview_contains_no_smil(self) -> None:
        tags = {_local_name(element.tag) for element in self.root.iter()}
        for tag in ("animate", "animateMotion", "animateTransform", "set"):
            self.assertNotIn(tag, tags)

    def test_four_growth_panels(self) -> None:
        panels = [element for element in self.root.iter()
                  if element.get("data-growth") is not None]
        self.assertEqual(len(panels), 4)
        for index, panel in enumerate(panels):
            time = self.build.times[index]
            self.assertAlmostEqual(float(panel.get("data-growth", "nan")),
                                   time, places=9)
            self.assertEqual(int(panel.get("data-branches", "-1")),
                             len(self.build.tree.states(time)))

    def test_ids_are_unique_and_references_resolve(self) -> None:
        ids = [element.get("id") for element in self.root.iter()
               if element.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        references: set[str] = set()
        for element in self.root.iter():
            for value in element.attrib.values():
                references.update(re.findall(r"url\(#([^)]+)\)", value))
        self.assertTrue(references)
        self.assertEqual(references - set(ids), set())

    def test_paths_are_valid(self) -> None:
        paths = [element for element in self.root.iter()
                 if _local_name(element.tag) == "path"]
        self.assertTrue(paths)
        for index, element in enumerate(paths):
            ok, error = validate_path_data(element.get("d", ""))
            self.assertTrue(ok, f"path {index}: {error}")

    def test_path_counts_match_growth_states(self) -> None:
        paths = [element for element in self.root.iter()
                 if _local_name(element.tag) == "path"]
        expected = sum(len(self.build.tree.states(time))
                       for time in self.build.times)
        closed = sum(1 for element in paths
                     if element.get("d", "").strip().endswith("Z"))
        self.assertEqual(closed, expected * 2)
        self.assertEqual(len(paths) - closed, expected)

    def test_preview_metadata(self) -> None:
        text = "".join(element.text or "" for element in self.root.iter())
        self.assertIn("SYMBIOTEX", text)
        self.assertIn("PHASE 2B", text)
        self.assertIn(f"{self.build.tree.stats.branches} BRANCHES", text)
        self.assertIn(self.build.tree.stats.seed_digest, text)
        self.assertEqual(self.root.get("data-seed"),
                         self.build.tree.config.root_seed)

    def test_keep_out_overlay_is_present(self) -> None:
        text = "".join(element.text or "" for element in self.root.iter())
        self.assertIn("KEEP-OUT", text)
        self.assertTrue(any(element.get("stroke-dasharray")
                            for element in self.root.iter()))

    def test_preview_stays_within_size_budget(self) -> None:
        self.assertLessEqual(len(self.build.svg.encode("utf-8")), 1_500_000)

    def test_growth_times_are_sorted_and_complete(self) -> None:
        self.assertEqual(tuple(sorted(self.build.times)), self.build.times)
        self.assertEqual(len(set(self.build.times)), len(self.build.times))
        self.assertEqual(self.build.times[-1], 1.0)

    def test_invalid_growth_times_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            build_preview(times=(0.1, 0.2, 0.3))
        with self.assertRaises(ValueError):
            build_preview(times=(0.1, 0.1, 0.5, 1.0))
        with self.assertRaises(ValueError):
            build_preview(times=(-0.1, 0.3, 0.6, 1.0))


if __name__ == "__main__":
    unittest.main()
