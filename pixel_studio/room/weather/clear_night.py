"""Deep navy night window sky with twinkling stars and crescent moon."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.weather.moon import draw_moon
from pixel_studio.room.weather.stars import draw_stars


def draw_clear_night(buf: PixelBuffer, palette: Palette, frame: int, x: int, y: int, w: int, h: int) -> None:
    buf.fill_rect(x, y, w, h, palette.weather_rgba("night_sky"))
    draw_stars(buf, palette, frame)
    draw_moon(buf, palette)
