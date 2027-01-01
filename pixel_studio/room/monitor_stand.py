"""Compact slate monitor stand neck and base resting on the desktop."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_monitor_stand(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(157, 86, 12, 3, palette.room_rgba("monitor_outer"))
    buf.fill_rect(147, 88, 32, 2, palette.room_rgba("monitor_bezel"))
