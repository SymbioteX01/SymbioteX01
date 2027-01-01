"""Serialize a pixelated grayscale avatar as run-length-encoded SVG rectangles."""
from __future__ import annotations

from pathlib import Path

from pixel_studio.avatar.contrast import enhance_contrast
from pixel_studio.avatar.crop import square_crop
from pixel_studio.avatar.fallback import build_fallback_avatar
from pixel_studio.avatar.grayscale import to_grayscale
from pixel_studio.avatar.loader import load_avatar_image
from pixel_studio.avatar.quantize import pixelize_gray


def build_avatar_svg_group(
    source_path: Path | None,
    x: int,
    y: int,
    size: int = 96,
    grid_size: int = 28,
) -> str:
    if source_path is not None and source_path.exists():
        img = load_avatar_image(source_path)
        gray = pixelize_gray(enhance_contrast(to_grayscale(square_crop(img)), 1.25), grid_size=grid_size)
    else:
        gray = build_fallback_avatar(grid_size=grid_size)

    cell = size / float(grid_size)
    parts = [
        f'<rect x="{x - 3}" y="{y - 3}" width="{size + 6}" height="{size + 6}" fill="#0D1117" stroke="#FFFFFF" stroke-width="2"/>'
    ]
    for ry in range(grid_size):
        rx = 0
        while rx < grid_size:
            val = gray.getpixel((rx, ry))
            start = rx
            while rx < grid_size and gray.getpixel((rx, ry)) == val:
                rx += 1
            hex_c = f"#{val:02X}{val:02X}{val:02X}"
            px = x + start * cell
            py = y + ry * cell
            pw = (rx - start) * cell
            parts.append(
                f'<rect x="{px:.2f}" y="{py:.2f}" width="{pw + 0.08:.2f}" height="{cell + 0.08:.2f}" fill="{hex_c}" shape-rendering="crispEdges"/>'
            )
    return "".join(parts)
