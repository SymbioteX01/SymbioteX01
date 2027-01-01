"""Dark hour and minute clock hands driven by current local IST time."""
from __future__ import annotations

import math

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.primitives import draw_line
from pixel_studio.palette import Palette


def draw_clock_hands(buf: PixelBuffer, palette: Palette, hour: int = 12, minute: int = 0) -> None:
    cx, cy = 269, 25
    hand = palette.room_rgba("clock_hand")
    min_angle = math.radians(minute * 6 - 90)
    hour_angle = math.radians(((hour % 12) + minute / 60.0) * 30 - 90)
    mx = cx + int(round(math.cos(min_angle) * 6))
    my = cy + int(round(math.sin(min_angle) * 6))
    hx = cx + int(round(math.cos(hour_angle) * 4))
    hy = cy + int(round(math.sin(hour_angle) * 4))
    draw_line(buf, cx, cy, mx, my, hand)
    draw_line(buf, cx, cy, hx, hy, hand)
    buf.set_pixel(cx, cy, hand)
