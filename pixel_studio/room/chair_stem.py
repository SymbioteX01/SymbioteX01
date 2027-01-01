"""Vertical center pedestal stem of the foreground office chair."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_chair_stem(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(169, 103, 4, 10, palette.room_rgba("chair_stem"))
