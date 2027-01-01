"""Warm golden-orange sleeping cat torso sitting on the wooden floor."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_cat_body(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(252, 108, 22, 8, palette.room_rgba("cat_body"))
    buf.fill_rect(252, 108, 18, 1, palette.room_rgba("cat_hi"))
