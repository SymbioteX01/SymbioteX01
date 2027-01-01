"""Render a 16x16 pixel icon inside a rounded colored tile as inline SVG."""
from __future__ import annotations

from pixel_studio.icons.badge import get_icon_grid


def render_icon_svg(
    icon_name: str,
    x: int,
    y: int,
    size: int = 72,
    tile_bg: str = "#7E7226",
    tile_border: str = "#9E9036",
    fg_light: str = "#F2DC5D",
    fg_mid: str = "#C7B243",
) -> str:
    grid = get_icon_grid(icon_name)
    pad = 4
    cell = (size - pad * 2) / 16.0
    parts = [
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="8" fill="{tile_bg}" stroke="{tile_border}" stroke-width="1"/>'
    ]
    for ry, row in enumerate(grid):
        for rx, ch in enumerate(row):
            if ch == ".":
                continue
            color = fg_light if ch == "#" else fg_mid
            px = x + pad + rx * cell
            py = y + pad + ry * cell
            parts.append(
                f'<rect x="{px:.2f}" y="{py:.2f}" width="{cell + 0.08:.2f}" height="{cell + 0.08:.2f}" fill="{color}" shape-rendering="crispEdges"/>'
            )
    return "".join(parts)
