"""Minimalist dark office chair backrest overlapping the lower-right desk."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_chair_back(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(176, 80, 6, 24, palette.room_rgba("chair_back"))
    buf.fill_rect(176, 80, 1, 24, palette.room_rgba("chair_hi"))
