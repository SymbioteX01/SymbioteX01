"""Dark storm sky with heavy rain and brief pixel lightning flash."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.weather.rain import DROP_SEEDS
from pixel_studio.room.weather.clouds import draw_cloud


def draw_storm(buf: PixelBuffer, palette: Palette, frame: int, x: int, y: int, w: int, h: int) -> None:
    buf.fill_rect(x, y, w, h, palette.weather_rgba("storm_sky"))
    draw_cloud(buf, x + 6, y + 4, palette.weather_rgba("cloudy_dark"), width=28)
    draw_cloud(buf, x + 36, y + 10, palette.weather_rgba("cloudy_dark"), width=28)
    drop = palette.weather_rgba("rain_drop")
    for dx, start_y in DROP_SEEDS:
        py = y + ((start_y + frame * 4) % h)
        buf.fill_rect(x + dx, py, 2, 5, drop)
    if frame % 32 in (14, 15):
        bolt = palette.weather_rgba("storm_bolt")
        buf.fill_rect(x + 42, y + 16, 4, 10, bolt)
        buf.fill_rect(x + 38, y + 24, 6, 4, bolt)
        buf.fill_rect(x + 40, y + 28, 3, 12, bolt)
