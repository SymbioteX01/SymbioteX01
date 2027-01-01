"""Subtle contact shadow strips under floor-standing furniture and cat."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_floor_shadows(buf: PixelBuffer, palette: Palette) -> None:
    sh = palette.room_rgba("floor_seam", 150)
    # Plant pot shadow
    buf.fill_rect(53, 114, 18, 2, sh)
    # Desk leg shadows
    buf.fill_rect(103, 114, 7, 2, sh)
    buf.fill_rect(212, 114, 7, 2, sh)
    # Chair base shadow
    buf.fill_rect(161, 115, 19, 2, sh)
    # Cat shadow
    buf.fill_rect(249, 115, 28, 2, sh)
