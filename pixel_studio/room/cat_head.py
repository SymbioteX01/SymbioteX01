"""Square pixel cat head tucked upright on the right side of the body."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_cat_head(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(266, 104, 9, 8, palette.room_rgba("cat_body"))
