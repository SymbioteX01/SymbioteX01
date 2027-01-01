"""Floating animated pixel 'Z' rising softly above the sleeping cat."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette

Z_BITMAP = (
    "#####",
    "....#",
    "...#.",
    "..#..",
    ".#...",
    "#####",
)


def draw_cat_zzz(buf: PixelBuffer, palette: Palette, frame: int) -> None:
    phase = (frame // 2) % 16
    if phase >= 13:
        return
    rise = phase // 2
    alpha = max(60, 220 - phase * 12)
    color = palette.room_rgba("cat_zzz", alpha)
    zx = 281 + (1 if phase >= 6 else 0)
    zy = 94 - rise
    for ry, row in enumerate(Z_BITMAP):
        for rx, bit in enumerate(row):
            if bit == "#":
                buf.set_pixel(zx + rx, zy + ry, color)
