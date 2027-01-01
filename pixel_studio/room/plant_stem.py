"""Central vertical pixel stem supporting staggered green leaves."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_plant_stem(buf: PixelBuffer, palette: Palette) -> None:
    buf.fill_rect(61, 81, 2, 19, palette.room_rgba("plant_stem"))
