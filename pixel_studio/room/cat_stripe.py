"""Darker amber horizontal stripe along the sleeping cat's back."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_cat_stripe(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(255, 111, 14, 1, palette.room_rgba("cat_stripe"))
