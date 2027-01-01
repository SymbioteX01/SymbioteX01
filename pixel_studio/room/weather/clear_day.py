"""Bright sky-blue daytime window with pixel sun and gentle drifting cloud."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.weather.clouds import draw_cloud
from pixel_studio.room.weather.sun import draw_sun


def draw_clear_day(buf: PixelBuffer, palette: Palette, frame: int, x: int, y: int, w: int, h: int) -> None:
    buf.fill_rect(x, y, w, h, palette.weather_rgba("day_sky"))
    drift = ((frame // 8) % 4) - 1
    draw_cloud(buf, x + 10 + drift, y + 8, palette.weather_rgba("day_cloud"), width=18)
    draw_sun(buf, palette, frame)
