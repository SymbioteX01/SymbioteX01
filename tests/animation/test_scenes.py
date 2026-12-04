"""Compiled scene contracts shared by the animated and still variants."""
from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET

from scripts.animation.scenes import SCENES
from scripts.animation.sigil import build as build_sigil

SMIL = {"animate", "animatetransform", "animatemotion", "set"}


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def parse(text: str) -> ET.Element:
    return ET.fromstring(text)


def count(root: ET.Element, name: str) -> int:
    return sum(1 for element in root.iter() if local_name(element.tag) == name)


def smil_count(root: ET.Element) -> int:
    return sum(1 for element in root.iter() if local_name(element.tag) in SMIL)


class SceneContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.built = {key: (entry["animated"](), entry["still"]())
                     for key, entry in SCENES.items()}

    def test_all_scenes_build_and_parse(self) -> None:
        for key, (animated, still) in self.built.items():
            with self.subTest(scene=key):
                self.assertTrue(animated.startswith("<svg"))
                self.assertTrue(still.startswith("<svg"))
                parse(animated)
                parse(still)

    def test_dimensions_title_and_description(self) -> None:
        for key, entry in SCENES.items():
            spec = entry["spec"]
            animated, still = self.built[key]
            for text in (animated, still):
                root = parse(text)
                self.assertEqual(root.get("width"), str(spec.width))
                self.assertEqual(root.get("height"), str(spec.height))
                self.assertEqual(root.get("viewBox"), f"0 0 {spec.width} {spec.height}")
                children = {local_name(child.tag) for child in root}
                self.assertIn("title", children)
                self.assertIn("desc", children)
                self.assertIn(spec.title, text)

    def test_animation_split(self) -> None:
        for key, (animated, still) in self.built.items():
            with self.subTest(scene=key):
                self.assertGreater(smil_count(parse(animated)), 0)
                self.assertEqual(smil_count(parse(still)), 0)
                self.assertNotIn("<animate", still.lower())
                self.assertNotIn("<set", still.lower())

    def test_geometry_matches_between_variants(self) -> None:
        for key, (animated, still) in self.built.items():
            with self.subTest(scene=key):
                a_root = parse(animated)
                s_root = parse(still)
                # Pulse markers are sampled as static dots in the still, so
                # circle counts are allowed to differ for the neural scene.
                for name in ("path", "use", "line", "ellipse", "rect"):
                    self.assertEqual(count(a_root, name), count(s_root, name), name)
                self.assertEqual(
                    len({element.get("id") for element in a_root.iter()
                         if element.get("id")}),
                    len({element.get("id") for element in s_root.iter()
                         if element.get("id")}),
                )

    def test_ids_are_unique_and_references_resolve(self) -> None:
        for key, (animated, still) in self.built.items():
            for label, text in (("animated", animated), ("still", still)):
                with self.subTest(scene=key, variant=label):
                    root = parse(text)
                    ids = [element.get("id") for element in root.iter()
                           if element.get("id")]
                    self.assertEqual(len(ids), len(set(ids)))
                    known = set(ids)
                    for element in root.iter():
                        for value in element.attrib.values():
                            for match in re.finditer(r"url\(#([^)]+)\)", value):
                                self.assertIn(match.group(1), known)
                            if local_name(element.tag) == "use":
                                self.assertTrue(element.get("href", "").startswith("#"))
                                self.assertIn(element.get("href")[1:], known)

    def test_no_runtime_or_external_content(self) -> None:
        forbidden = ("<script", "<foreignobject", "<iframe", "<image",
                     "@font-face", "@import", "data:image", "url(http",
                     "url(data:", "animation:", "@keyframes")
        for key, (animated, still) in self.built.items():
            for label, text in (("animated", animated), ("still", still)):
                with self.subTest(scene=key, variant=label):
                    lowered = text.lower()
                    for token in forbidden:
                        self.assertNotIn(token, lowered)

    def test_every_path_is_valid(self) -> None:
        from scripts.animation.validate_assets import valid_path_data
        for key, (animated, still) in self.built.items():
            for label, text in (("animated", animated), ("still", still)):
                root = parse(text)
                for element in root.iter():
                    if local_name(element.tag) == "path":
                        ok, reason = valid_path_data(element.get("d", ""))
                        self.assertTrue(ok, f"{key}/{label}: {reason}")

    def test_still_uses_freeze_pose(self) -> None:
        # The still compiler must not emit timing attributes or SMIL.
        for key, (_, still) in self.built.items():
            with self.subTest(scene=key):
                self.assertNotIn("dur=", still)
                self.assertNotIn("keyTimes=", still)
                self.assertNotIn("repeatCount=", still)

    def test_sigil_is_true_static(self) -> None:
        sigil = build_sigil()
        root = parse(sigil)
        self.assertEqual(root.get("width"), "900")
        self.assertEqual(root.get("height"), "900")
        self.assertEqual(smil_count(root), 0)
        self.assertNotIn("<animate", sigil.lower())
        self.assertIn("SYMBIOTEX", sigil)


if __name__ == "__main__":
    unittest.main()
