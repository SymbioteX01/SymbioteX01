"""Angled protruding amber cat tail with subtle animated bob."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_cat_tail(buf: PixelBuffer, palette: Palette, frame: int) -> None:
    tail = palette.room_rgba("cat_tail")
    bob = -1 if (frame // 8) % 2 == 1 else 0
    buf.fill_rect(245, 112 + bob, 4, 2, tail)
    buf.fill_rect(248, 111 + bob // 2, 4, 2, tail)
    buf.fill_rect(250, 111, 3, 2, tail)
