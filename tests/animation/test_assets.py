"""Rendered asset, GIF and manifest validation tests."""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

from scripts.animation import build, validate_assets
from scripts.animation.scenes import SCENES

ROOT = Path(__file__).resolve().parents[2]
MOTION = ROOT / "assets" / "motion"


class AssetValidationTests(unittest.TestCase):
    def test_asset_validator_passes(self) -> None:
        validate_assets.PASSES = 0
        validate_assets.FAILURES = []
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = validate_assets.main(["--skip-determinism"])
        self.assertEqual(code, 0, output.getvalue())
        self.assertIn("PASS:", output.getvalue())

    def test_build_check_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/animation/build.py", "--check"],
            cwd=ROOT, capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS:", result.stdout)

    def test_manifest_metadata(self) -> None:
        manifest = json.loads((MOTION / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["schema"], 1)
        self.assertEqual(set(manifest["scenes"]), set(SCENES))
        for key, entry in SCENES.items():
            spec = entry["spec"]
            record = manifest["scenes"][key]
            self.assertEqual(record["width"], spec.width)
            self.assertEqual(record["height"], spec.height)
            self.assertEqual(record["duration"], spec.duration)
            self.assertEqual(record["frame_count"], spec.frame_count)
            self.assertEqual(record["frame_duration_ms"], 80)
            self.assertEqual(record["seed"], spec.seed)
            self.assertIsNotNone(record["files"]["gif"])

    def test_gif_metadata_and_global_palette(self) -> None:
        for key, entry in SCENES.items():
            spec = entry["spec"]
            path = MOTION / spec.gif_name
            data = path.read_bytes()
            global_table, local_tables = validate_assets._gif_color_tables(data)
            self.assertTrue(global_table, key)
            self.assertEqual(local_tables, 0, key)
            with Image.open(path) as image:
                self.assertEqual((image.width, image.height),
                                 (spec.gif_width, spec.gif_height))
                self.assertEqual(image.n_frames, spec.frame_count)
                self.assertEqual(image.info.get("loop"), 0)
                durations = []
                for index in range(image.n_frames):
                    image.seek(index)
                    durations.append(image.info.get("duration"))
                self.assertEqual(set(durations), {80}, key)

    def test_stills_are_zero_smil(self) -> None:
        for entry in SCENES.values():
            spec = entry["spec"]
            raw = (MOTION / spec.still_name).read_text(encoding="utf-8")
            root = ET.fromstring(raw)
            count = sum(1 for element in root.iter()
                        if element.tag.rsplit("}", 1)[-1].lower()
                        in {"animate", "animatetransform", "animatemotion", "set"})
            self.assertEqual(count, 0, spec.still_name)
            self.assertNotIn("dur=", raw)

    def test_phase1_sigil_is_preserved(self) -> None:
        old = ROOT / "assets" / "logo" / "symbiotex-sigil-static.svg"
        new = ROOT / "assets" / "logo" / "symbiotex-sigil-still.svg"
        self.assertTrue(old.exists())
        self.assertTrue(new.exists())
        self.assertNotEqual(old.read_bytes(), new.read_bytes())
        self.assertEqual(
            validate_assets._smil_count(ET.fromstring(new.read_text(encoding="utf-8"))),
            0,
        )

    def test_readme_reduced_motion_contract(self) -> None:
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("<picture>", text)
        self.assertIn('media="(prefers-reduced-motion: reduce)"', text)
        self.assertIn("assets/hero/hero-still.webp", text)
        self.assertIn("assets/hero/hero-beyond-the-wall.webp", text)
        self.assertIn("docs/asset-attribution.md", text)
        self.assertTrue((ROOT / "docs" / "MOTION.md").exists())
        self.assertNotIn('<img src="assets/motion/tendril-growth.svg"', text)
        self.assertNotIn('<img src="assets/motion/neural-network.svg"', text)

    def test_no_external_references_in_motion_assets(self) -> None:
        for path in sorted(MOTION.glob("*.svg")):
            raw = path.read_text(encoding="utf-8").lower()
            for token in ("<script", "<foreignobject", "<image", "url(http",
                          "url(data:", "@import", "@font-face"):
                self.assertNotIn(token, raw, f"{path.name}: {token}")

    def test_manifest_bytes_are_reproducible(self) -> None:
        self.assertEqual(
            build.MANIFEST_PATH.read_bytes(),
            build.manifest_bytes(build.make_manifest()),
        )


if __name__ == "__main__":
    unittest.main()
