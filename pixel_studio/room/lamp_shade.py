"""Glowing golden-yellow pixel lamp bar peeking left of the monitor."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_lamp_shade(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(104, 46, 16, 1, palette.room_rgba("lamp_shade_hi"))
    buf.fill_rect(104, 47, 16, 4, palette.room_rgba("lamp_shade"))
    buf.fill_rect(104, 51, 16, 1, palette.room_rgba("lamp_shade_low"))
