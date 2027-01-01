"""Dark outer circular frame for the wall clock."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.primitives import fill_circle
from pixel_studio.palette import Palette


def draw_clock_rim(buf: PixelBuffer, palette: Palette) -> tuple[int, int, int]:
    cx, cy, r = 269, 25, 10
    fill_circle(buf, cx, cy, r, palette.room_rgba("clock_rim"))
    return (cx, cy, r)
