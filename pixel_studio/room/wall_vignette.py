"""Subtle top shadow band grounding the room ceiling edge."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.constants import ROOM_W


def draw_wall_vignette(buf: PixelBuffer, palette: Palette) -> None:
    top_shadow = palette.room_rgba("wall_top_shadow")
    buf.fill_rect(0, 0, ROOM_W, 3, top_shadow)
    buf.fill_rect(0, 3, ROOM_W, 2, palette.room_rgba("wall_top_shadow", 140))
