"""Warm brown wooden windowsill extending past the window frame."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_window_sill(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(15, 75, 84, 1, palette.room_rgba("window_sill_top"))
    buf.fill_rect(15, 76, 84, 2, palette.room_rgba("window_sill_main"))
    buf.fill_rect(15, 78, 84, 1, palette.room_rgba("window_sill_shadow"))
