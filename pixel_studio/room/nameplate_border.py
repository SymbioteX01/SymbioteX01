"""Thick dark outline border framing the cream pixel nameplate."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.primitives import draw_rect_outline
from pixel_studio.palette import Palette


def draw_nameplate_border(buf: PixelBuffer, palette: Palette, x: int, y: int, w: int, h: int) -> None:
    draw_rect_outline(buf, x, y, w, h, palette.room_rgba("nameplate_border"), thickness=2)
