"""Icy pale sky with clouds and drifting white pixel snowflakes."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.weather.clouds import draw_cloud

FLAKE_SEEDS = (
    (5, 2, 0), (14, 15, 1), (24, 31, 2), (35, 8, 3),
    (44, 24, 1), (55, 12, 0), (65, 36, 2), (19, 44, 3),
    (39, 42, 0), (58, 46, 1),
)


def draw_snow(buf: PixelBuffer, palette: Palette, frame: int, x: int, y: int, w: int, h: int) -> None:
    buf.fill_rect(x, y, w, h, palette.weather_rgba("snow_sky"))
    cloud = palette.weather_rgba("snow_cloud")
    flake = palette.weather_rgba("snow_flake")
    draw_cloud(buf, x + 12, y + 7, cloud, width=18)
    draw_cloud(buf, x + 38, y + 19, cloud, width=20)
    for fx, sy, sway in FLAKE_SEEDS:
        py = y + ((sy + frame * 2) % h)
        ox = 1 if ((frame // 4 + sway) % 2 == 0) else -1
        buf.fill_rect(x + ((fx + ox) % w), py, 2, 2, flake)
