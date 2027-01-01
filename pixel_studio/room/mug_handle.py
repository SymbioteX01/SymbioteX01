"""Pixel handle on the right side of the coffee mug."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_mug_handle(buf: PixelBuffer, palette: Palette) -> None:
    body = palette.room_rgba("mug_body")
    buf.fill_rect(207, 81, 3, 2, body)
    buf.fill_rect(208, 83, 2, 3, body)
    buf.fill_rect(207, 86, 3, 2, body)
