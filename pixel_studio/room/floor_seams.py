"""Horizontal seams and staggered vertical joints across floorboards."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.constants import FLOOR_Y, ROOM_W


def draw_floor_seams(buf: PixelBuffer, palette: Palette) -> None:
    seam = palette.room_rgba("floor_seam")
    buf.fill_rect(0, FLOOR_Y + 7, ROOM_W, 1, seam)
    buf.fill_rect(0, FLOOR_Y + 14, ROOM_W, 1, seam)
    for x in (48, 126, 208, 286):
        buf.fill_rect(x, FLOOR_Y + 2, 1, 5, seam)
    for x in (20, 96, 174, 248):
        buf.fill_rect(x, FLOOR_Y + 8, 1, 6, seam)
    for x in (68, 148, 232, 304):
        buf.fill_rect(x, FLOOR_Y + 15, 1, 7, seam)
