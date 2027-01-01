"""Muted overcast sky with layered drifting clouds."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.weather.clouds import draw_cloud


def draw_cloudy(buf: PixelBuffer, palette: Palette, frame: int, x: int, y: int, w: int, h: int) -> None:
    buf.fill_rect(x, y, w, h, palette.weather_rgba("cloudy_sky"))
    shift_a = (frame // 4) % 8 - 2
    shift_b = (frame // 6) % 6 - 3
    draw_cloud(buf, x + 6 + shift_a, y + 7, palette.weather_rgba("cloudy_light"), width=22)
    draw_cloud(buf, x + 36 - shift_b, y + 14, palette.weather_rgba("cloudy_dark"), width=26)
    draw_cloud(buf, x + 18 + shift_b, y + 32, palette.weather_rgba("cloudy_light"), width=20)
