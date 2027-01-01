"""Upper floating wooden bookshelf holding programming language books."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_shelf_upper(buf: PixelBuffer, palette: Palette) -> tuple[int, int]:
    x, y, w = 240, 56, 66
    buf.fill_rect(x, y, w, 1, palette.room_rgba("shelf_top"))
    buf.fill_rect(x, y + 1, w, 2, palette.room_rgba("shelf_front"))
    buf.fill_rect(x, y + 3, w, 1, palette.room_rgba("shelf_shadow"))
    return (x, y)
