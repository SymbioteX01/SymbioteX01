#!/usr/bin/env python3
"""Render the Phase 2B tendril specimen as a deterministic still.

The preview is a diagnostic plate, not a production scene. It shows four
growth states of one seeded tree, the keep-out zone and the live branch stats.
The SVG contains no SMIL; Phase 2C will compile the motion.

Usage:
    python -m scripts.animation.preview
    python scripts/animation/preview.py --out tmp/phase2b --scale 1.5
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.animation.config import TendrilConfig, preview_config
from scripts.animation.tendril import TendrilTree, build_tendril_tree
from scripts.build.geometry import ribbon_polygon
from scripts.build.palette import (BLACK, DEEP, DIM, DISPLAY, HOT, LINE,
                                   LINE_SOFT, RED, SILVER_BRIGHT, SILVER_DIM,
                                   WHITE)
from scripts.build.svgkit import (circle, doc, esc, label, line,
                                  linear_gradient, n, path, radial_gradient,
                                  rect)

ROOT = Path(__file__).resolve().parents[2]

WIDTH = 1280
HEIGHT = 520
MARGIN = 28
PANEL_W = 291
PANEL_H = 340
PANEL_Y = 108
PANEL_X = (28, 339, 650, 961)
GROWTH_TIMES = (0.55, 0.75, 0.92, 1.0)

CHROME_CANDIDATES = [
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


@dataclass(frozen=True)
class PreviewBuild:
    """A built still and the geometry it came from."""

    svg: str
    tree: TendrilTree
    times: tuple[float, ...]
    width: int
    height: int


def find_chrome() -> str | None:
    for candidate in CHROME_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    return None


def _base_defs() -> str:
    return (
        radial_gradient(
            "preview-panel",
            [(0, "#0C0C10", .96), (.62, "#060608", .98), (1, BLACK, 1)],
        )
        + linear_gradient(
            "preview-flesh",
            [(0, "#5E626B", None), (.24, "#35383F", None),
             (.64, "#1B1C21", None), (1, "#0A0A0C", None)],
            x1=0, y1=0, x2=0, y2=1,
        )
        + linear_gradient(
            "preview-vein",
            [(0, DEEP, None), (.38, RED, None),
             (.74, SILVER_DIM, None), (1, SILVER_BRIGHT, None)],
            x1=600, y1=360, x2=300, y2=0, units="userSpaceOnUse",
        )
    )


def _panel_defs(index: int) -> str:
    x = PANEL_X[index]
    y = PANEL_Y
    return (
        f'<clipPath id="preview-clip-{index}">'
        f'<rect x="{n(x + 1)}" y="{n(y + 1)}" width="{n(PANEL_W - 2)}" '
        f'height="{n(PANEL_H - 2)}" rx="2"/>'
        "</clipPath>"
    )


def _content_bbox(tree: TendrilTree) -> tuple[float, float, float, float]:
    """The union of full-tree geometry, keep-out zones and the origin."""
    xs: list[float] = []
    ys: list[float] = []
    for node in tree.nodes():
        for point in node.spine:
            xs.append(point[0])
            ys.append(point[1])
        for point in ribbon_polygon(node.spine, node.widths):
            xs.append(point[0])
            ys.append(point[1])
    for zone in tree.config.keep_out:
        if zone.kind == "rect":
            xs.extend((zone.x - zone.margin,
                       zone.x + zone.w + zone.margin))
            ys.extend((zone.y - zone.margin,
                       zone.y + zone.h + zone.margin))
        else:
            xs.extend((zone.x - zone.r - zone.margin,
                       zone.x + zone.r + zone.margin))
            ys.extend((zone.y - zone.r - zone.margin,
                       zone.y + zone.r + zone.margin))
    xs.append(tree.config.origin[0])
    ys.append(tree.config.origin[1])

    pad = 8.0
    min_x, max_x = min(xs) - pad, max(xs) + pad
    min_y, max_y = min(ys) - pad, max(ys) + pad
    return min_x, min_y, max_x - min_x, max_y - min_y


def _panel_body(tree: TendrilTree, time: float, index: int) -> str:
    x = PANEL_X[index]
    y = PANEL_Y
    states = tree.states(time)
    total_length = sum(state.length for state in states)
    bbox_x, bbox_y, bbox_w, bbox_h = _content_bbox(tree)

    content_w = PANEL_W - 28
    content_h = PANEL_H - 56
    scale = min(content_w / bbox_w, content_h / bbox_h)
    offset_x = x + (PANEL_W - bbox_w * scale) / 2 - bbox_x * scale
    offset_y = y + 30 + (content_h - bbox_h * scale) / 2 - bbox_y * scale

    parts = [
        rect(x, y, PANEL_W, PANEL_H, fill="url(#preview-panel)",
             stroke=LINE_SOFT, sw=.8, rx=2),
        label(x + 14, y + 20, f"0{index + 1} / GROWTH", 8.5, SILVER_DIM,
              tracking=1.9),
        label(x + PANEL_W - 14, y + 20, f"{int(round(time * 100)):02d}%",
              8.5, RED, anchor="end", tracking=1.4),
    ]

    inner: list[str] = []
    for zone in tree.config.keep_out:
        if zone.kind == "rect":
            inner.append(rect(
                zone.x - zone.margin,
                zone.y - zone.margin,
                zone.w + zone.margin * 2,
                zone.h + zone.margin * 2,
                fill="none", stroke=DEEP, sw=.7, opacity=.55,
                extra='stroke-dasharray="3 5"',
            ))
            inner.append(label(zone.x, zone.y - 5, "KEEP-OUT", 7.5, DIM,
                               tracking=1.4))
        else:
            inner.append(circle(
                zone.x, zone.y, zone.r + zone.margin, fill="none",
                stroke=DEEP, sw=.7, opacity=.55,
                extra='stroke-dasharray="3 5"',
            ))
            inner.append(label(zone.x, zone.y - zone.r - zone.margin - 4,
                               "KEEP-OUT", 7.5, DIM, anchor="middle",
                               tracking=1.4))

    # A restrained crimson underglow, then the symbiote-black ribbon bodies.
    for state in states:
        inner.append(path(state.ribbon, fill="none", stroke=RED, sw=4.5,
                          opacity=.025))
    for state in states:
        inner.append(path(state.ribbon, fill="url(#preview-flesh)",
                          stroke="#7B7F87", sw=.3, opacity=.22))

    # Veins carry the signal. Depth controls weight and brightness.
    for state in states:
        stroke_width = 1.1 if state.depth == 0 else .8 if state.depth == 1 else .55
        opacity = .65 if state.depth == 0 else .55 if state.depth == 1 else .42
        inner.append(path(state.vein, fill="none", stroke="url(#preview-vein)",
                          sw=stroke_width, opacity=opacity,
                          extra='stroke-linecap="round"'))

    # Silver-hot tips on the primary and secondary branches only.
    for state in states:
        if state.depth > 1 or state.growth < .08:
            continue
        radius = 2.2 if state.depth == 0 else 1.35
        inner.append(circle(state.tip[0], state.tip[1], radius,
                            fill=HOT if state.depth == 0 else RED, opacity=.9))
        inner.append(circle(state.tip[0], state.tip[1], radius * .34,
                            fill=WHITE, opacity=.75))

    origin_x, origin_y = tree.config.origin
    inner.append(circle(origin_x, origin_y, 5.5, fill="none", stroke=RED,
                        sw=.7, opacity=.48))
    inner.append(circle(origin_x, origin_y, 2.2, fill=RED, opacity=.9))
    inner.append(circle(origin_x, origin_y, .7, fill=WHITE, opacity=.8))

    parts.append(f'<g clip-path="url(#preview-clip-{index})">')
    parts.append(
        f'<g data-growth="{n(time, 2)}" data-branches="{len(states)}" '
        f'transform="translate({n(offset_x, 2)} {n(offset_y, 2)}) '
        f'scale({n(scale, 4)})">'
    )
    parts.extend(inner)
    parts.append("</g></g>")

    parts.append(label(x + 14, y + PANEL_H - 10,
                       f"{len(states):02d} BRANCHES", 7.5, DIM, tracking=1.3))
    parts.append(label(x + PANEL_W - 14, y + PANEL_H - 10,
                       f"{n(total_length, 0)} U", 7.5, DIM, anchor="end",
                       tracking=1.3))
    parts.append(rect(x, y, PANEL_W, PANEL_H, fill="none", stroke=LINE,
                      sw=.8, rx=2, opacity=.85))
    return "".join(parts)


def _header(tree: TendrilTree) -> str:
    return "".join([
        rect(MARGIN, 30, 4, 26, fill=RED, opacity=.95),
        label(MARGIN + 16, 44, "SYMBIOTEX", 18, WHITE, tracking=3.6,
              weight=600, family=DISPLAY),
        label(MARGIN + 16, 62, "ORGANIC MOTION ENGINE / TENDRIL SPECIMEN",
              9, SILVER_DIM, tracking=2.1),
        label(WIDTH - MARGIN, 42, "PHASE 2B", 10, RED, anchor="end",
              tracking=2.4),
        label(WIDTH - MARGIN, 58, "DETERMINISTIC / BOUNDS-ENFORCED",
              8.5, DIM, anchor="end", tracking=1.8),
        line(MARGIN, 82, WIDTH - MARGIN, 82, LINE, .8, .55),
        line(MARGIN, 82, MARGIN + 156, 82, RED, 1.2, .9),
    ])


def _footer(tree: TendrilTree) -> str:
    return "".join([
        line(MARGIN, 474, WIDTH - MARGIN, 474, LINE, .8, .45),
        label(MARGIN, 488,
              f"SEED {tree.config.root_seed} / DIGEST {tree.stats.seed_digest}",
              7.5, DIM, tracking=1.1),
        label(WIDTH - MARGIN, 488,
              f"{tree.stats.branches} BRANCHES / {tree.stats.points} POINTS / "
              f"DEPTH {tree.stats.max_depth}",
              7.5, DIM, anchor="end", tracking=1.1),
    ])


def build_preview(config: TendrilConfig | None = None,
                  times: Sequence[float] = GROWTH_TIMES) -> PreviewBuild:
    """Build the deterministic Phase 2B still SVG."""
    config = config or preview_config()
    times = tuple(sorted(float(value) for value in times))
    if len(times) != 4:
        raise ValueError("the preview plate expects exactly four growth times")
    if len(set(times)) != len(times):
        raise ValueError("growth times must be unique")
    if any(not 0.0 <= value <= 1.0 for value in times):
        raise ValueError("growth times must stay within 0..1")

    tree = build_tendril_tree(config)
    defs = _base_defs() + "".join(_panel_defs(index) for index in range(4))
    body = (
        _header(tree)
        + "".join(_panel_body(tree, time, index)
                  for index, time in enumerate(times))
        + _footer(tree)
    )
    title = "SYMBIOTEX Phase 2B tendril specimen"
    desc = (
        "Four deterministic growth states of a recursive asymmetric tendril "
        "tree. Every branch is bounds-checked and keep-out checked."
    )
    svg = doc(
        WIDTH,
        HEIGHT,
        title,
        desc,
        defs,
        body,
        extra=f'data-phase="2B" data-seed="{esc(config.root_seed)}"',
    )
    return PreviewBuild(svg=svg, tree=tree, times=times,
                        width=WIDTH, height=HEIGHT)


def render_preview_png(svg_path: Path, png_path: Path,
                       scale: float = 1.0) -> None:
    """Render the preview SVG to PNG with the installed Chromium/Edge."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:  # pragma: no cover - local visual QA only
        raise SystemExit(
            "Playwright is required for PNG previews. Install it with "
            "python -m pip install -r scripts/requirements-dev.txt"
        ) from exc

    launch = {"headless": True, "args": ["--disable-gpu", "--hide-scrollbars"]}
    chrome = find_chrome()
    if chrome:
        launch["executable_path"] = chrome

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(**launch)
            page = browser.new_page(
                viewport={"width": WIDTH, "height": HEIGHT},
                device_scale_factor=max(0.25, float(scale)),
            )
            page.goto(svg_path.resolve().as_uri(), wait_until="load",
                      timeout=30000)
            page.wait_for_timeout(120)
            page.screenshot(path=str(png_path), full_page=False)
            browser.close()
    except Exception as exc:  # pragma: no cover - environment dependent
        raise SystemExit(
            "Chromium could not render the preview. Install Chrome/Edge or run: "
            "python -m playwright install chromium"
        ) from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="tmp/phase2b",
                        help="output directory (default: tmp/phase2b)")
    parser.add_argument("--scale", type=float, default=1.0,
                        help="PNG device scale factor (default: 1.0)")
    parser.add_argument("--no-png", action="store_true",
                        help="write only the SVG")
    args = parser.parse_args()

    out = Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    out.mkdir(parents=True, exist_ok=True)

    build = build_preview()
    svg_path = out / "tendril-preview.svg"
    with open(svg_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(build.svg)
    print(f"SVG  {svg_path}  {len(build.svg.encode('utf-8')) / 1024:.1f} KB")

    if not args.no_png:
        png_path = out / "tendril-preview.png"
        render_preview_png(svg_path, png_path, scale=args.scale)
        print(f"PNG  {png_path}  {png_path.stat().st_size / 1024:.1f} KB")

    print(
        f"tree {build.tree.stats.branches} branches / "
        f"{build.tree.stats.points} points / depth {build.tree.stats.max_depth} / "
        f"digest {build.tree.stats.seed_digest}"
    )
    print(f"growth states: {', '.join(f'{value:.2f}' for value in build.times)}")


if __name__ == "__main__":
    main()
