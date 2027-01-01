"""Misty slate sky with slow horizontal drifting haze bands."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_fog(buf: PixelBuffer, palette: Palette, frame: int, x: int, y: int, w: int, h: int) -> None:
    buf.fill_rect(x, y, w, h, palette.weather_rgba("fog_sky"))
    band = palette.weather_rgba("fog_band", 190)
    shift = (frame // 4) % 8
    for row, bw in ((8, 46), (20, 58), (34, 50), (44, 62)):
        buf.fill_rect(x + (shift % 6), y + row, bw, 5, band)
