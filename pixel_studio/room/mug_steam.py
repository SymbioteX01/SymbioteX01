"""Restrained animated pixel steam wisps drifting gently above the mug."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_mug_steam(buf: PixelBuffer, palette: Palette, frame: int) -> None:
    phase = (frame // 4) % 8
    steam_hi = palette.room_rgba("mug_steam", 110)
    steam_lo = palette.room_rgba("mug_steam", 60)
    ox = 0 if phase % 2 == 0 else 1
    y1 = 76 - (phase % 4)
    y2 = 72 - ((phase + 2) % 4)
    buf.fill_rect(200 + ox, y1, 1, 2, steam_hi)
    buf.fill_rect(203 - ox, y2, 1, 2, steam_lo)
