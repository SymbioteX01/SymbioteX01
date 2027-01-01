"""Draw pixel bitmap text directly onto a PixelBuffer."""
from __future__ import annotations

from typing import TYPE_CHECKING

from pixel_studio.fonts.engine import measure_text, text_pixels, tiny_text_pixels
from pixel_studio.fonts.metrics import DEFAULT_TRACKING

if TYPE_CHECKING:
    from pixel_studio.canvas.buffer import PixelBuffer


def draw_text(
    buf: PixelBuffer,
    text: str,
    x: int,
    y: int,
    color: tuple[int, int, int, int],
    scale: int = 1,
    tracking: int = DEFAULT_TRACKING,
) -> tuple[int, int]:
    for rx, ry, rw, rh in text_pixels(text, x=x, y=y, scale=scale, tracking=tracking):
        buf.fill_rect(rx, ry, rw, rh, color)
    return measure_text(text, scale=scale, tracking=tracking)


def draw_text_centered(
    buf: PixelBuffer,
    text: str,
    cx: int,
    y: int,
    color: tuple[int, int, int, int],
    scale: int = 1,
    tracking: int = DEFAULT_TRACKING,
) -> tuple[int, int]:
    tw, th = measure_text(text, scale=scale, tracking=tracking)
    draw_text(buf, text, cx - tw // 2, y, color, scale=scale, tracking=tracking)
    return tw, th


def draw_tiny_text(
    buf: PixelBuffer,
    text: str,
    x: int,
    y: int,
    color: tuple[int, int, int, int],
    scale: int = 1,
    tracking: int = 1,
) -> None:
    for rx, ry, rw, rh in tiny_text_pixels(text, x=x, y=y, scale=scale, tracking=tracking):
        buf.fill_rect(rx, ry, rw, rh, color)
