"""Payload budgets and build-cost guardrails."""
from __future__ import annotations

import time
import unittest
from pathlib import Path

from scripts.animation import perf
from scripts.animation.scenes import SCENES

ROOT = Path(__file__).resolve().parents[2]
MOTION = ROOT / "assets" / "motion"


class PayloadBudgetTests(unittest.TestCase):
    def test_svg_budgets(self) -> None:
        total = 0
        for key, entry in SCENES.items():
            spec = entry["spec"]
            for name in (spec.svg_name, spec.still_name):
                path = MOTION / name
                size = path.stat().st_size
                total += size
                self.assertLessEqual(size, 260 * 1024, name)
                self.assertGreater(size, 512, name)
        self.assertLessEqual(total, 600 * 1024)

    def test_gif_budgets(self) -> None:
        for entry in SCENES.values():
            spec = entry["spec"]
            path = MOTION / spec.gif_name
            self.assertTrue(path.exists(), spec.gif_name)
            self.assertLessEqual(path.stat().st_size, 8 * 1024 * 1024)
            self.assertGreater(path.stat().st_size, 1024)

    def test_readme_payload_budget(self) -> None:
        payload = perf.readme_payload()
        self.assertLessEqual(payload, perf.MAX_README_PAYLOAD)
        self.assertGreater(payload, 400 * 1024)

    def test_sigil_budget(self) -> None:
        sigil = ROOT / "assets" / "logo" / "symbiotex-sigil-still.svg"
        self.assertLessEqual(sigil.stat().st_size, 260 * 1024)

    def test_profile_shape(self) -> None:
        data = perf.profile()
        self.assertEqual(set(data["scenes"]), set(SCENES))
        self.assertGreater(data["totals"]["svg_bytes"], 0)
        self.assertGreater(data["totals"]["gif_bytes"], 0)
        self.assertIn("timings", data)
        self.assertIn("manifest", data["timings"])

    def test_build_times_are_bounded(self) -> None:
        for key, entry in SCENES.items():
            start = time.perf_counter()
            entry["animated"]()
            entry["still"]()
            elapsed = time.perf_counter() - start
            self.assertLess(elapsed, 5.0, f"{key} build took {elapsed:.2f}s")
        start = time.perf_counter()
        from scripts.animation import build
        build.make_manifest()
        self.assertLess(time.perf_counter() - start, 15.0)


if __name__ == "__main__":
    unittest.main()
