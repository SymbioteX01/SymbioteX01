"""Blocky glowing yellow pixel sun matching the reference daytime frame."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_sun(buf: PixelBuffer, palette: Palette, frame: int) -> None:
    sun = palette.weather_rgba("day_sun")
    hi = palette.weather_rgba("day_sun_hi")
    cx, cy = 74, 30
    buf.fill_rect(cx - 5, cy - 3, 10, 6, sun)
    buf.fill_rect(cx - 3, cy - 5, 6, 10, sun)
    if (frame // 8) % 2 == 0:
        buf.fill_rect(cx - 2, cy - 2, 4, 4, hi)
