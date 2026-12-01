#!/usr/bin/env python3
"""Render the social preview and an optional looping banner GIF.

The README uses the SVG hero directly. These raster exports exist for GitHub's
social-preview upload, messages and slide decks where SVG is not accepted.

Usage:
    python scripts/render_media.py
    python scripts/render_media.py --gif
"""
from __future__ import annotations

import argparse
import base64
import io
import re
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
HERO = ROOT / "assets" / "banner" / "hero.svg"
SOCIAL = ROOT / "assets" / "social" / "preview.png"
GIF = ROOT / "assets" / "banner" / "hero.gif"
CHROME_CANDIDATES = [
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def find_chrome() -> str | None:
    for candidate in CHROME_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    return None


def svg_data_url(path: Path) -> str:
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return "data:image/svg+xml;base64," + encoded


def _social_html(hero_url: str) -> str:
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; width: 1280px; height: 640px; background: #000; overflow: hidden; }}
  body {{ font-family: Consolas, 'SFMono-Regular', monospace; color: #6A6E76; }}
  .card {{ width: 1280px; height: 640px; position: relative; background: #000; }}
  .rule {{ position: absolute; left: 0; right: 0; height: 1px; background: #232328; }}
  .hero {{ position: absolute; left: 0; top: 96px; width: 1280px; height: 448px; }}
  .hero img {{ display: block; width: 1280px; height: 448px; object-fit: cover; }}
  .meta {{ position: absolute; left: 48px; right: 48px; bottom: 35px; display: flex;
           align-items: center; justify-content: space-between; font-size: 13px;
           letter-spacing: 2.4px; text-transform: uppercase; }}
  .meta b {{ color: #F7F8FA; font-weight: 400; }}
  .meta .red {{ color: #E50914; }}
  .top {{ position: absolute; top: 30px; left: 48px; right: 48px; display: flex;
          justify-content: space-between; font-size: 11px; letter-spacing: 3px;
          text-transform: uppercase; color: #62666E; }}
  .top .red {{ color: #E50914; }}
  .accent {{ position: absolute; left: 0; top: 0; width: 100%; height: 3px;
             background: linear-gradient(90deg, #000 0%, #8B0000 45%, #E50914 55%, #000 100%); }}
</style></head>
<body><div class="card">
  <div class="accent"></div>
  <div class="top"><span><b style="color:#F7F8FA">SYMBIOTEX</b>&nbsp;&nbsp;/&nbsp;&nbsp;GITHUB PROFILE</span>
    <span class="red">WE ARE VENOM.</span></div>
  <div class="hero"><img src="{hero_url}" alt=""></div>
  <div class="rule" style="bottom:96px"></div>
  <div class="meta"><span><b>AYUSH AMOL NAVALE</b> &nbsp;/&nbsp; MITAOE PUNE</span>
    <span>GITHUB.COM/<b>SYMBIOTEX01</b></span></div>
</div></body></html>"""


def _hero_inline(t: float = 0) -> str:
    text = HERO.read_text(encoding="utf-8")
    # The film-grain overlay is lovely in the SVG but turns into megabytes of
    # animated GIF noise. Strip only that full-canvas overlay for the GIF.
    text = re.sub(r'<rect[^>]*filter="url\(#hero-grain\)"[^>]*/>', "", text)
    return text.replace("<svg ", '<svg style="display:block;width:640px;height:224px" ', 1)


def render_social(page) -> None:
    html = _social_html(svg_data_url(HERO))
    page.set_viewport_size({"width": 1280, "height": 640})
    page.set_content(html)
    page.wait_for_timeout(1200)
    SOCIAL.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SOCIAL), full_page=False)
    print("wrote", SOCIAL.relative_to(ROOT))


def render_gif(page) -> None:
    page.set_viewport_size({"width": 640, "height": 224})
    page.set_content(
        "<!doctype html><style>html,body{margin:0;background:#000;overflow:hidden}"
        "svg{display:block}</style>" + _hero_inline()
    )
    page.wait_for_timeout(150)
    frames = []
    fps = 5
    duration = 12
    for i in range(duration * fps):
        t = i / fps
        page.evaluate("t => document.querySelector('svg').setCurrentTime(t)", t)
        page.wait_for_timeout(18)
        shot = page.screenshot()
        frames.append(Image.open(io.BytesIO(shot)).convert("RGB"))
    # One shared palette avoids per-frame colour tables and visible flicker.
    palette_source = frames[len(frames) // 2].quantize(
        colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    paletted = [
        frame.quantize(palette=palette_source, dither=Image.Dither.NONE)
        for frame in frames
    ]
    GIF.parent.mkdir(parents=True, exist_ok=True)
    paletted[0].save(
        GIF,
        save_all=True,
        append_images=paletted[1:],
        duration=int(1000 / fps),
        loop=0,
        optimize=True,
        disposal=2,
    )
    print("wrote", GIF.relative_to(ROOT), f"({GIF.stat().st_size / 1024 / 1024:.1f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gif", action="store_true", help="also render the 12-second banner GIF")
    args = parser.parse_args()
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
        render_social(page)
        if args.gif:
            render_gif(page)
        browser.close()


if __name__ == "__main__":
    main()
