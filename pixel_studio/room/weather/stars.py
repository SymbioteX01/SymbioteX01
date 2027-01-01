"""Twinkling pixel stars for the clear night window panes."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette

STAR_COORDS = (
    (31, 27, 2, 0),
    (46, 36, 1, 7),
    (66, 25, 1, 13),
    (83, 39, 2, 21),
    (34, 57, 2, 4),
    (49, 64, 1, 18),
    (74, 59, 1, 10),
)


def draw_stars(buf: PixelBuffer, palette: Palette, frame: int) -> None:
    bright = palette.weather_rgba("night_star_bright")
    dim = palette.weather_rgba("night_star_dim")
    for sx, sy, size, phase in STAR_COORDS:
        pulse = (frame + phase) % 16
        color = dim if pulse in (0, 1, 15) else bright
        buf.fill_rect(sx, sy, size, size, color)
