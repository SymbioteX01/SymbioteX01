#!/usr/bin/env python3
"""Render local SVG assets to PNG/GIF with Chromium for visual QA.

Usage:
    python scripts/preview_assets.py                  # key stills
    python scripts/preview_assets.py --gif            # also render the banner GIF

This script is a development tool. It uses the Chrome/Edge already installed on
the machine, so no browser download is required.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CHROME_CANDIDATES = [
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def find_chrome() -> str | None:
    for p in CHROME_CANDIDATES:
        if Path(p).exists():
            return p
    return None


def render_svg(page, svg_path: Path, png_path: Path, t: float = 0.0,
               scale: float = 1.0, width: int | None = None) -> None:
    text = svg_path.read_text(encoding="utf-8")
    if width:
        text = text.replace("<svg ", f'<svg style="width:{width}px;height:auto" ', 1)
    page.set_viewport_size({"width": int((width or 1600) * scale),
                            "height": int((900 if width else 900) * scale)})
    page.set_content(
        "<!doctype html><style>html,body{margin:0;padding:0;background:#000;overflow:hidden}"
        "svg{display:block;max-width:100%;height:auto}</style>" + text,
    )
    if t:
        page.evaluate("t => document.querySelector('svg').setCurrentTime(t)", t)
    page.wait_for_timeout(120)
    # Size to the SVG's actual viewBox.
    box = page.evaluate("""() => {
        const s = document.querySelector('svg');
        const r = s.getBoundingClientRect();
        return {w: Math.ceil(r.width), h: Math.ceil(r.height)};
    }""")
    page.set_viewport_size({"width": box["w"], "height": box["h"]})
    page.evaluate("t => document.querySelector('svg').setCurrentTime(t)", t)
    page.wait_for_timeout(120)
    page.screenshot(path=str(png_path), full_page=False)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gif", action="store_true")
    args = ap.parse_args()
    out = ROOT / "tmp" / "previews"
    out.mkdir(parents=True, exist_ok=True)
    targets = [
        ("assets/banner/hero.svg", "hero.png", 3.2),
        ("assets/logo/symbiotex-sigil.svg", "sigil.png", 1.5),
        ("assets/graphics/divider.svg", "divider.png", 2.0),
        ("assets/animations/neural-field.svg", "neural-field.png", 2.4),
        ("assets/graphics/constellation.svg", "constellation.png", 2.2),
        ("assets/projects/ayushverse.svg", "project-ayushverse.png", 2.4),
        ("assets/projects/netpulse.svg", "project-netpulse.png", 2.4),
        ("assets/projects/glucoguard.svg", "project-glucoguard.png", 2.4),
        ("assets/graphics/telemetry.svg", "telemetry.png", 2.0),
        ("assets/animations/snake-dark.svg", "snake-dark.png", 4.0),
        ("assets/animations/snake-light.svg", "snake-light.png", 4.0),
        ("assets/animations/signature.svg", "signature.png", 7.2),
    ]
    with sync_playwright() as p:
        launch = {"headless": True, "args": ["--disable-gpu", "--hide-scrollbars"]}
        chrome = find_chrome()
        if chrome:
            launch["executable_path"] = chrome
        try:
            browser = p.chromium.launch(**launch)
        except Exception as exc:
            raise SystemExit(
                "Chromium could not start. Install Chrome/Edge or run: "
                "python -m playwright install chromium"
            ) from exc
        page = browser.new_page(device_scale_factor=1)
        for rel, name, t in targets:
            path = ROOT / rel
            if path.exists():
                render_svg(page, path, out / name, t)
                print("rendered", name)
        if args.gif:
            print("GIF rendering is handled by scripts/render_media.py --gif")
        browser.close()


if __name__ == "__main__":
    main()
