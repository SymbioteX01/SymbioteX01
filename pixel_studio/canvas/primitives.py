"""Hard-edged pixel drawing primitives (no anti-aliasing)."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.color import RGBA


def draw_rect_outline(
    buf: PixelBuffer, x: int, y: int, w: int, h: int, color: RGBA, thickness: int = 1
) -> None:
    if w <= 0 or h <= 0 or thickness <= 0:
        return
    buf.fill_rect(x, y, w, thickness, color)
    buf.fill_rect(x, y + h - thickness, w, thickness, color)
    buf.fill_rect(x, y, thickness, h, color)
    buf.fill_rect(x + w - thickness, y, thickness, h, color)


def draw_line(buf: PixelBuffer, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
    """Bresenham integer line algorithm."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    cx, cy = x0, y0
    while True:
        buf.set_pixel(cx, cy, color)
        if cx == x1 and cy == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            cx += sx
        if e2 <= dx:
            err += dx
            cy += sy


def draw_thick_line(
    buf: PixelBuffer, x0: int, y0: int, x1: int, y1: int, color: RGBA, size: int = 2
) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    cx, cy = x0, y0
    off = size // 2
    while True:
        buf.fill_rect(cx - off, cy - off, size, size, color)
        if cx == x1 and cy == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            cx += sx
        if e2 <= dx:
            err += dx
            cy += sy


def fill_circle(buf: PixelBuffer, cx: int, cy: int, radius: int, color: RGBA) -> None:
    r2 = radius * radius
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy <= r2:
                buf.set_pixel(cx + dx, cy + dy, color)


def fill_trapezoid(
    buf: PixelBuffer,
    top_x0: int,
    top_x1: int,
    top_y: int,
    bot_x0: int,
    bot_x1: int,
    bot_y: int,
    color: RGBA,
) -> None:
    height = max(1, bot_y - top_y)
    for py in range(top_y, bot_y + 1):
        t = (py - top_y) / height
        lx = int(round(top_x0 + (bot_x0 - top_x0) * t))
        rx = int(round(top_x1 + (bot_x1 - top_x1) * t))
        if rx >= lx:
            buf.fill_rect(lx, py, rx - lx + 1, 1, color)
