"""Measure and rasterize 5x7 bitmap text onto pixel buffers."""
from __future__ import annotations

from pixel_studio.fonts.compact_digits import TINY_GLYPHS
from pixel_studio.fonts.metrics import DEFAULT_TRACKING, GLYPH_HEIGHT, GLYPH_WIDTH
from pixel_studio.fonts.registry import get_glyph


def measure_text(text: str, scale: int = 1, tracking: int = DEFAULT_TRACKING) -> tuple[int, int]:
    if not text:
        return 0, GLYPH_HEIGHT * scale
    cols = len(text) * GLYPH_WIDTH + max(0, len(text) - 1) * tracking
    return cols * scale, GLYPH_HEIGHT * scale


def text_pixels(
    text: str,
    x: int = 0,
    y: int = 0,
    scale: int = 1,
    tracking: int = DEFAULT_TRACKING,
) -> list[tuple[int, int, int, int]]:
    rects: list[tuple[int, int, int, int]] = []
    cursor_x = x
    for ch in text:
        rows = get_glyph(ch)
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "#":
                    rects.append((cursor_x + rx * scale, y + ry * scale, scale, scale))
        cursor_x += (GLYPH_WIDTH + tracking) * scale
    return rects


def tiny_text_pixels(
    text: str,
    x: int = 0,
    y: int = 0,
    scale: int = 1,
    tracking: int = 1,
) -> list[tuple[int, int, int, int]]:
    rects: list[tuple[int, int, int, int]] = []
    cursor_x = x
    for ch in text.upper():
        rows = TINY_GLYPHS.get(ch, TINY_GLYPHS[" "])
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "#":
                    rects.append((cursor_x + rx * scale, y + ry * scale, scale, scale))
        cursor_x += (3 + tracking) * scale
    return rects
