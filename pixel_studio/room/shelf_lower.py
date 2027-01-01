"""Clean lower floating wooden shelf matching the reference composition."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_shelf_lower(buf: PixelBuffer, palette: Palette) -> None:
    x, y, w = 240, 82, 66
    buf.fill_rect(x, y, w, 1, palette.room_rgba("shelf_top"))
    buf.fill_rect(x, y + 1, w, 2, palette.room_rgba("shelf_front"))
    buf.fill_rect(x, y + 3, w, 1, palette.room_rgba("shelf_shadow"))
