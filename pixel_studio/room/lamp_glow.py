"""Restrained warm ambient pixel shimmer around the lamp shade."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_lamp_glow(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(103, 47, 1, 4, palette.room_rgba("lamp_shade", 80))
    buf.fill_rect(105, 45, 13, 1, palette.room_rgba("lamp_shade_hi", 65))
