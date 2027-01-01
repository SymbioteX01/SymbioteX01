"""Pointy pixel cat ears with darker amber inner tips."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_cat_ears(buf: PixelBuffer, palette: Palette) -> None:
    ear = palette.room_rgba("cat_ear_dark")
    buf.fill_rect(266, 101, 3, 3, ear)
    buf.fill_rect(272, 101, 3, 3, ear)
