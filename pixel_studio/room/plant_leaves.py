"""Staggered blocky horizontal pixel leaves matching the reference plant."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_plant_leaves(buf: PixelBuffer, palette: Palette) -> None:
    main = palette.room_rgba("plant_leaf_main")
    hi = palette.room_rgba("plant_leaf_hi")
    leaves = (
        (61, 80, 10, 4),   # top-right
        (53, 84, 9, 4),    # upper-left
        (62, 88, 13, 4),   # mid-right wide
        (50, 91, 11, 4),   # lower-left wide
    )
    for lx, ly, lw, lh in leaves:
        buf.fill_rect(lx, ly, lw, lh, main)
        buf.fill_rect(lx, ly, lw, 1, hi)
