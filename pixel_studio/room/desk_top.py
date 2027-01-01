"""Warm walnut desk tabletop spanning the center of the room."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_desk_top(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(96, 90, 130, 1, palette.room_rgba("desk_top_hi"))
    buf.fill_rect(96, 91, 130, 4, palette.room_rgba("desk_top"))
