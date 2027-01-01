"""Darker underside apron framing the front edge of the desk."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_desk_edge(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(96, 95, 130, 2, palette.room_rgba("desk_edge"))
