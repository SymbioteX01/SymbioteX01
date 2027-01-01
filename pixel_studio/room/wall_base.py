"""Paint the deep navy back wall base layer."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.constants import FLOOR_Y, ROOM_W


def draw_wall_base(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(0, 0, ROOM_W, FLOOR_Y, palette.room_rgba("wall_base"))
