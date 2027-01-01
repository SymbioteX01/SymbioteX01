"""Dark soil line sitting at the top opening of the terracotta pot."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_plant_soil(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(54, 100, 16, 2, palette.room_rgba("plant_soil"))
