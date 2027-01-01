"""Horizontal seat slab of the foreground dark office chair."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_chair_seat(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(157, 100, 25, 4, palette.room_rgba("chair_back"))
    buf.fill_rect(157, 100, 25, 1, palette.room_rgba("chair_hi"))
