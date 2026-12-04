#!/usr/bin/env python3
"""Export the three motion scenes as deterministic, looping GIFs.

The SVG files remain the source of truth. This exporter drives the same SMIL
timeline in headless Chromium at a fixed 12.5 FPS, quantizes every frame against
one shared palette and writes an 80 ms-per-frame GIF. No network access, no
runtime JavaScript in the assets and no wall-clock sampling: frame N is always
``N / fps`` seconds into the loop.

Usage:
    python scripts/animation/export.py
    python scripts/animation/export.py --scene banner-organic
    python scripts/animation/export.py --colors 96
"""
from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.animation.scenes import SCENES

ROOT = Path(__file__).resolve().parents[2]
MOTION_DIR = ROOT / "assets" / "motion"
CHROME_CANDIDATES = [
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
MAX_GIF_BYTES = 8 * 1024 * 1024


def find_chrome() -> str | None:
    for candidate in CHROME_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    return None


def _page_html(svg: str, width: int, height: int) -> str:
    return (
        "<!doctype html><html><head><meta charset=\"utf-8\"><style>"
        "*{box-sizing:border-box}html,body{margin:0;padding:0;background:#000;"
        f"width:{width}px;height:{height}px;overflow:hidden}}"
        f"svg{{display:block;width:{width}px;height:{height}px}}"
        "</style></head><body>"
        + svg
        + "</body></html>"
    )


def capture_frames(page, spec, animated: str, colors: int) -> list[Image.Image]:
    """Render one full loop and return RGB frames at the scene's GIF size."""
    page.set_viewport_size({"width": spec.gif_width, "height": spec.gif_height})
    page.set_content(_page_html(animated, spec.gif_width, spec.gif_height))
    page.wait_for_timeout(120)
    frames: list[Image.Image] = []
    for index in range(spec.frame_count):
        seconds = index / spec.fps
        page.evaluate(
            "t => { const svg = document.querySelector('svg');"
            " if (svg && svg.setCurrentTime) svg.setCurrentTime(t); }",
            seconds,
        )
        shot = page.screenshot()
        frames.append(Image.open(io.BytesIO(shot)).convert("RGB"))
        if index and index % 20 == 0:
            print(f"    frame {index}/{spec.frame_count}")
    return frames


def shared_palette(frames: list[Image.Image], colors: int) -> Image.Image:
    """Quantize a representative contact sheet to one global palette."""
    stride = max(1, len(frames) // 12)
    sample = frames[::stride][:12]
    width = max(frame.width for frame in sample)
    height = sum(frame.height for frame in sample)
    sheet = Image.new("RGB", (width, height), (0, 0, 0))
    top = 0
    for frame in sample:
        sheet.paste(frame, (0, top))
        top += frame.height
    return sheet.quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                          dither=Image.Dither.NONE)


def save_gif(path: Path, frames: list[Image.Image], palette: Image.Image,
             frame_duration_ms: int) -> None:
    paletted = [
        frame.quantize(palette=palette, dither=Image.Dither.NONE)
        for frame in frames
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    # Passing one explicit palette writes a single global colour table; without
    # it Pillow gives every optimized frame a local table. disposal=1 then lets
    # Pillow store only changed pixels while remaining pixel-identical.
    paletted[0].save(
        path,
        save_all=True,
        append_images=paletted[1:],
        duration=frame_duration_ms,
        loop=0,
        optimize=True,
        disposal=1,
        palette=palette.getpalette(),
    )


def export_scene(page, key: str, colors: int) -> Path:
    entry = SCENES[key]
    spec = entry["spec"]
    animated = entry["animated"]()
    print(f"  {spec.key}: {spec.frame_count} frames at {spec.fps:g} FPS")
    frames = capture_frames(page, spec, animated, colors)
    palette = shared_palette(frames, colors)
    target = MOTION_DIR / spec.gif_name
    save_gif(target, frames, palette, spec.frame_duration_ms)
    size = target.stat().st_size
    if size > MAX_GIF_BYTES:
        raise ValueError(
            f"{spec.gif_name} is {size / 1024 / 1024:.1f} MB, "
            f"over the {MAX_GIF_BYTES // 1024 // 1024} MB export budget"
        )
    print(f"  wrote assets/motion/{spec.gif_name} ({size / 1024:.0f} KB)")
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", action="append", choices=sorted(SCENES),
                        help="export only the named scene (repeatable)")
    parser.add_argument("--colors", type=int, default=96,
                        help="global GIF palette size (default: 96)")
    args = parser.parse_args(argv)
    if not 16 <= args.colors <= 256:
        parser.error("--colors must be between 16 and 256")

    keys = args.scene or list(SCENES)
    print("SYMBIOTEX motion export")
    print("-" * 48)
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
        try:
            for key in keys:
                export_scene(page, key, args.colors)
        finally:
            browser.close()
    print("-" * 48)
    print(f"PASS: exported {len(keys)} GIF(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
