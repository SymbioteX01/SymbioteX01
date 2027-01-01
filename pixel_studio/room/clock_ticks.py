"""Minimal cardinal hour tick pixels on the wall clock face."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_clock_ticks(buf: PixelBuffer, palette: Palette) -> None:
    tick = palette.room_rgba("clock_shade")
    buf.set_pixel(269, 18, tick)
    buf.set_pixel(269, 32, tick)
    buf.set_pixel(262, 25, tick)
    buf.set_pixel(276, 25, tick)
