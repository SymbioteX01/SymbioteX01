"""Drifting pixel clouds shared across day, rain, snow, and cloudy scenes."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.color import RGBA


def draw_cloud(buf: PixelBuffer, x: int, y: int, color: RGBA, width: int = 16) -> None:
    buf.fill_rect(x, y + 3, width, 4, color)
    top_w = max(4, width - 6)
    buf.fill_rect(x + 3, y, top_w, 3, color)
