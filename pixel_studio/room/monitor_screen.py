"""Deep blue-charcoal CRT terminal screen surface."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_monitor_screen(buf: PixelBuffer, palette: Palette) -> tuple[int, int, int, int]:
    sx, sy, sw, sh = 121, 40, 84, 42
    buf.fill_rect(sx, sy, sw, sh, palette.room_rgba("monitor_screen"))
    # Subtle top scan tint
    buf.fill_rect(sx, sy, sw, 2, palette.room_rgba("monitor_screen_hi"))
    return (sx, sy, sw, sh)
