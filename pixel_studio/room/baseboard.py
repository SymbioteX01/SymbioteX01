"""Dark baseboard trim separating the navy wall from the wooden floor."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.constants import FLOOR_Y, ROOM_W


def draw_baseboard(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(0, FLOOR_Y - 2, ROOM_W, 2, palette.room_rgba("baseboard"))
