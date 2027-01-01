"""Warm dark walnut floor base layer."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.constants import FLOOR_Y, ROOM_H, ROOM_W


def draw_floor_base(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(0, FLOOR_Y, ROOM_W, 2, palette.room_rgba("floor_top"))
    buf.fill_rect(0, FLOOR_Y + 2, ROOM_W, ROOM_H - (FLOOR_Y + 2), palette.room_rgba("floor_plank_a"))
