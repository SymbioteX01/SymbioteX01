"""Outer dark casing border around the center workstation monitor."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.primitives import draw_rect_outline
from pixel_studio.palette import Palette


def draw_monitor_outer(buf: PixelBuffer, palette: Palette) -> tuple[int, int, int, int]:
    x, y, w, h = 117, 36, 92, 50
    draw_rect_outline(buf, x, y, w, h, palette.room_rgba("monitor_outer"), thickness=1)
    return (x + 1, y + 1, w - 2, h - 2)
