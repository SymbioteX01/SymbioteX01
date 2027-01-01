"""Render green pixel star icon and star count inside a project card."""
from __future__ import annotations

from pixel_studio.fonts.svg_text import pixel_text_svg_path
from pixel_studio.palette import Palette

STAR_GRID = (
    "..#..",
    "..#..",
    "#####",
    ".###.",
    ".#.#.",
)


def render_project_stars(stars: int, x: int, y: int, palette: Palette) -> str:
    color = palette.dash("accent_green")
    s_parts = []
    px = 2.0
    for ry, row in enumerate(STAR_GRID):
        for rx, ch in enumerate(row):
            if ch == "#":
                s_parts.append(
                    f'<rect x="{x + rx * px:g}" y="{y + ry * px:g}" width="{px:g}" height="{px:g}" fill="{color}" shape-rendering="crispEdges"/>'
                )
    num = pixel_text_svg_path(str(stars), x=x + 17, y=y - 1, fill=color, scale=1.7, tracking=1)
    return "".join(s_parts) + num
