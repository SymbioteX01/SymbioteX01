"""Blit and overlay helpers between PixelBuffer instances."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer


def blit(dst: PixelBuffer, src: PixelBuffer, dx: int, dy: int) -> None:
    for sy in range(src.height):
        for sx in range(src.width):
            px = src.get_pixel(sx, sy)
            if px[3] > 0:
                dst.set_pixel(dx + sx, dy + sy, px)
