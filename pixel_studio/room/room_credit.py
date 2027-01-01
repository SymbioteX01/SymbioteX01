"""Tiny muted bottom-right room identifier label."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.fonts.compact_digits import measure_tiny
from pixel_studio.fonts.renderer import draw_tiny_text
from pixel_studio.palette import Palette
from pixel_studio.room.constants import ROOM_H, ROOM_W


def draw_room_credit(buf: PixelBuffer, palette: Palette, label: str = "SYMBIOTEX01") -> None:
    tw, th = measure_tiny(label, scale=1, tracking=1)
    draw_tiny_text(buf, label, ROOM_W - tw - 5, ROOM_H - th - 4, palette.room_rgba("watermark", 180))
