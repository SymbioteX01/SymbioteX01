"""Muted warm diagonal trapezoid light cone beneath the yellow desk lamp."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.primitives import fill_trapezoid
from pixel_studio.palette import Palette


def draw_lamp_cone(buf: PixelBuffer, palette: Palette) -> None:
    fill_trapezoid(
        buf,
        top_x0=104,
        top_x1=120,
        top_y=52,
        bot_x0=90,
        bot_x1=122,
        bot_y=90,
        color=palette.room_rgba("lamp_cone", 175),
    )
