"""Reduced-motion markup and browser media-selection tests."""
from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
MOTION = ROOT / "assets" / "motion"


def smil_count(path: Path) -> int:
    root = ET.fromstring(path.read_text(encoding="utf-8"))
    return sum(1 for element in root.iter()
               if element.tag.rsplit("}", 1)[-1].lower()
               in {"animate", "animatetransform", "animatemotion", "set"})


class ReducedMotionMarkupTests(unittest.TestCase):
    def test_picture_uses_still_source(self) -> None:
        from PIL import Image

        text = README.read_text(encoding="utf-8")
        picture = re.search(r"<picture>.*?</picture>", text, re.S)
        self.assertIsNotNone(picture)
        block = picture.group(0)
        self.assertIn('media="(prefers-reduced-motion: reduce)"', block)
        self.assertIn("assets/hero/hero-still.webp", block)
        self.assertIn('src="assets/hero/hero-beyond-the-wall.webp"', block)
        self.assertLess(block.index("<source"), block.index("<img"))
        hero_animated = ROOT / "assets" / "hero" / "hero-beyond-the-wall.webp"
        hero_still = ROOT / "assets" / "hero" / "hero-still.webp"
        with Image.open(hero_animated) as anim_img, Image.open(hero_still) as still_img:
            self.assertGreater(getattr(anim_img, "n_frames", 1), 1)
            self.assertEqual(getattr(still_img, "n_frames", 1), 1)
            self.assertEqual(anim_img.size, still_img.size)

    def test_still_is_static_and_same_canvas(self) -> None:
        animated = MOTION / "banner-organic.svg"
        still = MOTION / "banner-organic-still.svg"
        self.assertGreater(smil_count(animated), 0)
        self.assertEqual(smil_count(still), 0)
        a_root = ET.fromstring(animated.read_text(encoding="utf-8"))
        s_root = ET.fromstring(still.read_text(encoding="utf-8"))
        self.assertEqual(a_root.get("viewBox"), s_root.get("viewBox"))
        self.assertEqual(a_root.get("width"), s_root.get("width"))
        self.assertEqual(a_root.get("height"), s_root.get("height"))

    def test_stills_have_no_css_animation(self) -> None:
        for path in MOTION.glob("*-still.svg"):
            lowered = path.read_text(encoding="utf-8").lower()
            self.assertNotIn("animation:", lowered, path.name)
            self.assertNotIn("@keyframes", lowered, path.name)
            self.assertNotIn("<animate", lowered, path.name)

    def test_browser_selects_still_under_reduced_motion(self) -> None:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Playwright is not installed")
        animated = (MOTION / "banner-organic.svg").resolve().as_uri()
        still = (MOTION / "banner-organic-still.svg").resolve().as_uri()
        html = (
            "<!doctype html><style>html,body{margin:0;background:#000}</style>"
            "<picture>"
            f'<source media="(prefers-reduced-motion: reduce)" srcset="{still}">'
            f'<img id="banner" src="{animated}" width="800" alt="test">'
            "</picture>"
        )
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True,
                                            args=["--disable-gpu"])
                try:
                    normal = browser.new_context()
                    page = normal.new_page()
                    page.set_content(html)
                    page.wait_for_timeout(100)
                    normal_src = page.evaluate(
                        "() => document.querySelector('#banner').currentSrc")
                    reduced = browser.new_context(reduced_motion="reduce")
                    reduced_page = reduced.new_page()
                    reduced_page.set_content(html)
                    reduced_page.wait_for_timeout(100)
                    reduced_src = reduced_page.evaluate(
                        "() => document.querySelector('#banner').currentSrc")
                    matches = reduced_page.evaluate(
                        "() => matchMedia('(prefers-reduced-motion: reduce)').matches")
                finally:
                    browser.close()
        except Exception as exc:  # pragma: no cover - environment dependent
            self.skipTest(f"Chromium could not start: {exc}")
        self.assertIn("banner-organic.svg", normal_src)
        self.assertIn("banner-organic-still.svg", reduced_src)
        self.assertTrue(matches)


if __name__ == "__main__":
    unittest.main()
