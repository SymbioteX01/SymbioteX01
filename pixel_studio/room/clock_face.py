"""Cream circular wall clock face matching the reference room."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.primitives import fill_circle
from pixel_studio.palette import Palette


def draw_clock_face(buf: PixelBuffer, palette: Palette) -> None:
    fill_circle(buf, 269, 25, 8, palette.room_rgba("clock_face"))
    # Subtle inner right shadow rim
    buf.fill_rect(276, 23, 1, 5, palette.room_rgba("clock_shade"))
