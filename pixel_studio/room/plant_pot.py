"""Blocky terracotta square flower pot beneath the window."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_plant_pot(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(52, 99, 20, 3, palette.room_rgba("plant_pot_rim"))
    buf.fill_rect(54, 102, 16, 12, palette.room_rgba("plant_pot_body"))
    buf.fill_rect(67, 102, 3, 12, palette.room_rgba("plant_pot_shadow"))
    buf.fill_rect(54, 112, 16, 2, palette.room_rgba("plant_pot_shadow"))
