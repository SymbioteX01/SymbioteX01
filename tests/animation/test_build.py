"""Build determinism, manifest reproducibility and the checked-in gate."""
from __future__ import annotations

import json
import unittest

from scripts.animation import build
from scripts.animation.scenes import SCENES


class BuildTests(unittest.TestCase):
    def test_scene_builds_are_deterministic(self) -> None:
        for key, entry in SCENES.items():
            with self.subTest(scene=key):
                self.assertEqual(entry["animated"](), entry["animated"]())
                self.assertEqual(entry["still"](), entry["still"]())

    def test_manifest_is_deterministic(self) -> None:
        first = build.manifest_bytes(build.make_manifest())
        second = build.manifest_bytes(build.make_manifest())
        self.assertEqual(first, second)
        parsed = json.loads(first)
        self.assertEqual(parsed["schema"], build.SCHEMA)
        self.assertEqual(set(parsed["scenes"]), set(SCENES))

    def test_checked_in_assets_are_current(self) -> None:
        problems = build.check_assets()
        self.assertEqual(problems, [], "\n".join(problems))

    def test_manifest_file_matches_engine(self) -> None:
        expected = build.manifest_bytes(build.make_manifest())
        self.assertEqual(build.MANIFEST_PATH.read_bytes(), expected)

    def test_unknown_scene_is_rejected(self) -> None:
        with self.assertRaises(KeyError):
            build.build_scene("not-a-scene")

    def test_manifest_hashes_cover_every_svg(self) -> None:
        manifest = json.loads(build.MANIFEST_PATH.read_text(encoding="utf-8"))
        for key, entry in manifest["scenes"].items():
            for variant in ("animated", "still"):
                record = entry["files"][variant]
                path = build.ROOT / record["path"]
                self.assertTrue(path.exists(), f"{key}/{variant}")
                self.assertEqual(build._sha256(path.read_bytes()), record["sha256"])


if __name__ == "__main__":
    unittest.main()
