"""Alternating horizontal wooden floor plank bands."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.constants import FLOOR_Y, ROOM_W


def draw_floor_planks(buf: PixelBuffer, palette: Palette) -> None:
    plank_b = palette.room_rgba("floor_plank_b")
    buf.fill_rect(0, FLOOR_Y + 8, ROOM_W, 6, plank_b)
    buf.fill_rect(0, FLOOR_Y + 18, ROOM_W, 4, plank_b)
