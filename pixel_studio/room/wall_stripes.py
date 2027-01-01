"""Subtle vertical wallpaper stripes matching the reference navy wall."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette
from pixel_studio.room.constants import FLOOR_Y, ROOM_W, WALL_STRIPE_WIDTH


def draw_wall_stripes(buf: PixelBuffer, palette: Palette) -> None:
    stripe = palette.room_rgba("wall_stripe")
    for x in range(0, ROOM_W, WALL_STRIPE_WIDTH * 2):
        buf.fill_rect(x, 0, WALL_STRIPE_WIDTH, FLOOR_Y, stripe)
