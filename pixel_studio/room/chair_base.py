"""Minimal dark slate office chair T-base resting on the floor."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_chair_base(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(162, 113, 17, 3, palette.room_rgba("chair_stem"))
