#!/usr/bin/env python3
"""Rendered-output visual regression tests for the three motion scenes.

Baselines are platform-specific because Chromium resolves the small monospace
HUD copy through the operating system. The committed reference is generated on
Linux with the same Playwright Chromium build used by CI.

Usage:
    python -m unittest tests.animation.test_visual
    python tests/animation/test_visual.py --update-baselines
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import io
import json
import os
import sys
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
BASELINES = Path(__file__).resolve().parent / "baselines"
MANIFEST = BASELINES / "manifest.json"
RENDER_WIDTH = 800
TOLERANCE = {"mean": 1.5, "fraction": 0.02, "channel": 16}
UPDATE = os.environ.get("SYMBIOTEX_UPDATE_BASELINES") == "1"
CI = bool(os.environ.get("CI"))


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _html(svg: str, width: int, height: int) -> str:
    return (
        "<!doctype html><style>"
        "*{box-sizing:border-box}html,body{margin:0;padding:0;background:#000;"
        f"width:{width}px;height:{height}px;overflow:hidden}}"
        f"svg{{display:block;width:{width}px;height:{height}px}}"
        "</style>" + svg
    )


def _render(page, spec, svg: str, time: float | None) -> Image.Image:
    height = spec.gif_height
    page.set_viewport_size({"width": RENDER_WIDTH, "height": height})
    page.set_content(_html(svg, RENDER_WIDTH, height))
    if time is not None:
        page.evaluate(
            "t => { const svg = document.querySelector('svg');"
            " if (svg && svg.setCurrentTime) svg.setCurrentTime(t); }",
            time,
        )
    page.wait_for_timeout(120)
    return Image.open(io.BytesIO(page.screenshot())).convert("RGB")


def _diff_stats(first: Image.Image, second: Image.Image) -> tuple[float, float]:
    diff = ImageChops.difference(first, second)
    mean = sum(ImageStat.Stat(diff).mean) / 3.0
    # Combine the three bands with a pixelwise max instead of iterating
    # getdata(), which is deprecated in Pillow 12.
    bands = diff.split()
    brightest = ImageChops.lighter(ImageChops.lighter(bands[0], bands[1]),
                                   bands[2])
    histogram = brightest.histogram()
    total = first.width * first.height
    over = sum(histogram[TOLERANCE["channel"] + 1:])
    return mean, over / total if total else 0.0


def _launch(playwright):
    return playwright.chromium.launch(
        headless=True,
        args=["--disable-gpu", "--hide-scrollbars", "--font-render-hinting=none",
              "--disable-font-subpixel-positioning"],
    )


def _render_all(browser) -> tuple[dict[str, Image.Image], dict]:
    from scripts.animation.scenes import SCENES

    page = browser.new_page(device_scale_factor=1)
    images: dict[str, Image.Image] = {}
    sources: dict[str, dict[str, str]] = {}
    try:
        for key, entry in SCENES.items():
            spec = entry["spec"]
            animated = entry["animated"]()
            still = entry["still"]()
            sources[key] = {
                "animated": _sha256(animated.encode("utf-8")),
                "still": _sha256(still.encode("utf-8")),
            }
            images[f"{key}-still"] = _render(page, spec, still, None)
            images[f"{key}-animated-freeze"] = _render(
                page, spec, animated, spec.duration * spec.freeze_phase)
            images[f"{key}-animated-mid"] = _render(
                page, spec, animated, spec.duration * 0.25)
    finally:
        page.close()
    return images, sources


class VisualRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise unittest.SkipTest("Playwright is not installed")
        cls._playwright = sync_playwright().start()
        try:
            cls.browser = _launch(cls._playwright)
        except Exception as exc:  # pragma: no cover - environment dependent
            cls._playwright.stop()
            raise unittest.SkipTest(f"Chromium could not start: {exc}")
        cls.browser_version = cls.browser.version
        cls.manifest = None
        if MANIFEST.exists():
            cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls) -> None:
        if hasattr(cls, "browser"):
            cls.browser.close()
        if hasattr(cls, "_playwright"):
            cls._playwright.stop()

    def _write_baselines(self, images: dict[str, Image.Image], sources: dict) -> None:
        BASELINES.mkdir(parents=True, exist_ok=True)
        scenes = {}
        for key, source in sources.items():
            renders = {}
            for variant in ("still", "animated-freeze", "animated-mid"):
                name = f"{key}-{variant}.png"
                image = images[f"{key}-{variant}"]
                image.save(BASELINES / name, optimize=True)
                renders[variant] = {
                    "file": name,
                    "sha256": _sha256((BASELINES / name).read_bytes()),
                    "width": image.width,
                    "height": image.height,
                }
            scenes[key] = {"source_sha256": source, "renders": renders}
        manifest = {
            "schema": 1,
            "platform": sys.platform,
            "python": sys.version.split()[0],
            "playwright": importlib.metadata.version("playwright"),
            "chromium": self.browser_version,
            "render_width": RENDER_WIDTH,
            "tolerance": TOLERANCE,
            "scenes": scenes,
        }
        MANIFEST.write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    def test_visual_regression(self) -> None:
        images, sources = _render_all(self.browser)
        if UPDATE:
            self._write_baselines(images, sources)
            self.skipTest(f"updated {len(images)} baselines in {BASELINES}")
        if self.manifest is None:
            message = "visual baselines are missing; run --update-baselines on Linux"
            if CI:
                self.fail(message)
            self.skipTest(message)
        manifest = self.manifest
        if manifest.get("platform") != sys.platform:
            message = (
                f"baselines were generated on {manifest.get('platform')}, "
                f"this run is {sys.platform}"
            )
            if CI:
                self.fail(message + "; regenerate baselines on Linux")
            self.skipTest(message)
        self.assertEqual(manifest.get("render_width"), RENDER_WIDTH)
        self.assertEqual(manifest.get("tolerance"), TOLERANCE)
        self.assertEqual(manifest.get("scenes", {}).keys(), sources.keys())
        for key, source in sources.items():
            record = manifest["scenes"][key]
            self.assertEqual(record["source_sha256"], source,
                             f"stale baseline for {key}; regenerate on Linux")
            for variant in ("still", "animated-freeze", "animated-mid"):
                with self.subTest(scene=key, variant=variant):
                    baseline_path = BASELINES / record["renders"][variant]["file"]
                    baseline = Image.open(baseline_path).convert("RGB")
                    current = images[f"{key}-{variant}"]
                    self.assertEqual(baseline.size, current.size)
                    mean, fraction = _diff_stats(baseline, current)
                    if mean > TOLERANCE["mean"] or fraction > TOLERANCE["fraction"]:
                        diff_dir = BASELINES / "diffs"
                        diff_dir.mkdir(exist_ok=True)
                        ImageChops.difference(baseline, current).save(
                            diff_dir / f"{key}-{variant}.png")
                        self.fail(
                            f"{key}/{variant} differs: mean={mean:.3f}, "
                            f"pixels over {TOLERANCE['channel']}={fraction:.3%}; "
                            f"diff written to {diff_dir / (key + '-' + variant + '.png')}"
                        )
        # The animated freeze pose and the still should agree.
        for key in sources:
            mean, fraction = _diff_stats(images[f"{key}-still"],
                                         images[f"{key}-animated-freeze"])
            self.assertLessEqual(mean, TOLERANCE["mean"],
                                 f"{key}: still/freeze mean diff {mean:.3f}")
            self.assertLessEqual(fraction, TOLERANCE["fraction"],
                                 f"{key}: still/freeze pixel diff {fraction:.3%}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--update-baselines", action="store_true")
    args, remaining = parser.parse_known_args()
    if args.update_baselines:
        os.environ["SYMBIOTEX_UPDATE_BASELINES"] = "1"
        UPDATE = True
    unittest.main(argv=[sys.argv[0]] + remaining)
