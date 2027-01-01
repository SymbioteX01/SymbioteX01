"""Warm cream nameplate plaque mounted above the monitor."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_nameplate_plate(buf: PixelBuffer, palette: Palette, x: int, y: int, w: int, h: int) -> None:
    buf.fill_rect(x + 2, y + 2, w - 4, h - 4, palette.room_rgba("nameplate_bg"))
    buf.fill_rect(x + 2, y + h - 3, w - 4, 1, palette.room_rgba("nameplate_shade"))
