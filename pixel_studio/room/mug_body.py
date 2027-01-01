"""Cream-white ceramic coffee mug resting on the right side of the desk."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_mug_body(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(198, 79, 9, 11, palette.room_rgba("mug_body"))
    buf.fill_rect(205, 79, 2, 11, palette.room_rgba("mug_shade"))
