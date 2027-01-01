"""Minimal crisp pixel glint across window panes."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer


def draw_window_glare(buf: PixelBuffer, mode: str) -> None:
    alpha = 26 if mode != "clear_night" else 18
    glare = (255, 255, 255, alpha)
    buf.fill_rect(25, 21, 2, 8, glare)
    buf.fill_rect(61, 49, 2, 6, glare)
