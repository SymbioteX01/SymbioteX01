"""Sturdy dark walnut left and right desk legs meeting the floor."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_desk_legs(buf: PixelBuffer, palette: Palette) -> None:
    leg = palette.room_rgba("desk_leg")
    sh = palette.room_rgba("desk_leg_shadow")
    buf.fill_rect(104, 97, 5, 18, leg)
    buf.fill_rect(108, 97, 1, 18, sh)
    buf.fill_rect(213, 97, 5, 18, leg)
    buf.fill_rect(217, 97, 1, 18, sh)
