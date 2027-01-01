"""Medium slate-gray monitor bezel matching the reference CRT frame."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_monitor_bezel(buf: PixelBuffer, palette: Palette) -> tuple[int, int, int, int]:
    buf.fill_rect(118, 37, 90, 48, palette.room_rgba("monitor_bezel"))
    buf.fill_rect(118, 37, 90, 1, palette.room_rgba("monitor_bezel_hi"))
    return (121, 40, 84, 42)
