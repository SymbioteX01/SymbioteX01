"""Overcast slate sky with clouds and seamlessly falling pixel raindrops."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.weather.clouds import draw_cloud

DROP_SEEDS = (
    (4, 3), (12, 19), (20, 9), (29, 27), (38, 12),
    (46, 33), (54, 6), (62, 22), (68, 15), (16, 40),
    (34, 44), (50, 38),
)


def draw_rain(buf: PixelBuffer, palette: Palette, frame: int, x: int, y: int, w: int, h: int) -> None:
    buf.fill_rect(x, y, w, h, palette.weather_rgba("rain_sky"))
    drop = palette.weather_rgba("rain_drop")
    cloud = palette.weather_rgba("rain_cloud")
    draw_cloud(buf, x + 11, y + 6, cloud, width=19)
    draw_cloud(buf, x + 38, y + 18, cloud, width=20)
    draw_cloud(buf, x + 18, y + 33, cloud, width=18)
    for dx, start_y in DROP_SEEDS:
        py = y + ((start_y + frame * 3) % h)
        buf.fill_rect(x + dx, py, 2, 4, drop)
