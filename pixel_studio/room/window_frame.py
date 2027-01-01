"""Thick dark navy window outer frame and inner recess trim."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.primitives import draw_rect_outline
from pixel_studio.palette import Palette


def draw_window_frame(buf: PixelBuffer, palette: Palette) -> tuple[int, int, int, int]:
    x, y, w, h = 19, 15, 76, 60
    draw_rect_outline(buf, x, y, w, h, palette.room_rgba("window_frame_outer"), thickness=3)
    draw_rect_outline(buf, x + 2, y + 2, w - 4, h - 4, palette.room_rgba("window_frame_inner"), thickness=1)
    return (x + 3, y + 3, w - 6, h - 6)
