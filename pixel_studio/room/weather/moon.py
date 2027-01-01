"""Iconic pixel L-shaped crescent moon matching the reference Reel."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_moon(buf: PixelBuffer, palette: Palette) -> None:
    moon = palette.weather_rgba("night_moon")
    # Crisp blocky crescent positioned in top-right pane
    buf.fill_rect(70, 26, 3, 9, moon)
    buf.fill_rect(70, 32, 9, 3, moon)
