"""Crossbar muntins dividing the window into 2x2 panes."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_window_muntins(buf: PixelBuffer, palette: Palette) -> None:
    frame = palette.room_rgba("window_frame_outer")
    # Vertical and horizontal crossbars centered inside (22..92, 18..72)
    buf.fill_rect(56, 18, 2, 54, frame)
    buf.fill_rect(22, 44, 70, 2, frame)
