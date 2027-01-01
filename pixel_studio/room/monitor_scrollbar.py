"""Tiny vertical scrollbar thumb hugging the right edge of the terminal screen."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.palette import Palette


def draw_monitor_scrollbar(buf: PixelBuffer, palette: Palette, frame: int, total_frames: int) -> None:
    track_y = 43
    track_h = 35
    thumb_h = 7
    progress = (frame % total_frames) / max(1, total_frames)
    ty = track_y + int(round(progress * (track_h - thumb_h)))
    buf.fill_rect(203, ty, 1, thumb_h, palette.room_rgba("monitor_scrollbar"))
