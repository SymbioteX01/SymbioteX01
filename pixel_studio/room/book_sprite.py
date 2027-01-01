"""Crisp vertical pixel book spine with highlight strip and cream page band."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.utils import hex_to_rgba


def draw_book(
    buf: PixelBuffer,
    x: int,
    shelf_y: int,
    width: int,
    height: int,
    color_hex: str,
    hi_hex: str,
) -> None:
    by = shelf_y - height
    main = hex_to_rgba(color_hex)
    hi = hex_to_rgba(hi_hex)
    band = (240, 232, 214, 255)
    buf.fill_rect(x, by, width, height, main)
    buf.fill_rect(x, by, 1, height, hi)
    if height >= 10:
        buf.fill_rect(x + 1, by + 2, max(1, width - 2), 1, band)
        buf.fill_rect(x + 1, shelf_y - 3, max(1, width - 2), 1, (0, 0, 0, 45))
