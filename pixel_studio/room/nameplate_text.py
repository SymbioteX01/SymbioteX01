"""Centered bold pixel-font username rendered inside the cream nameplate."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.fonts.engine import measure_text
from pixel_studio.fonts.renderer import draw_text_centered
from pixel_studio.palette import Palette
from pixel_studio.room.nameplate_border import draw_nameplate_border
from pixel_studio.room.nameplate_plate import draw_nameplate_plate


def draw_nameplate(buf: PixelBuffer, palette: Palette, label: str) -> tuple[int, int, int, int]:
    clean = label.strip().upper()[:14]
    tw, th = measure_text(clean, scale=1, tracking=1)
    pad_x = 10
    w = max(84, tw + pad_x * 2)
    h = 17
    x = 160 - w // 2
    y = 13
    draw_nameplate_plate(buf, palette, x, y, w, h)
    draw_nameplate_border(buf, palette, x, y, w, h)
    draw_text_centered(buf, clean, 160, y + (h - th) // 2, palette.room_rgba("nameplate_text"), scale=1, tracking=1)
    return (x, y, w, h)
