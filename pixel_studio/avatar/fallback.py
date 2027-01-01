"""Procedural fallback 16x16 monogram avatar when no portrait file is present."""
from __future__ import annotations

from PIL import Image


def build_fallback_avatar(grid_size: int = 28) -> Image.Image:
    img = Image.new("L", (grid_size, grid_size), 22)
    for y in range(4, grid_size - 4):
        for x in range(4, grid_size - 4):
            if x in (4, grid_size - 5) or y in (4, grid_size - 5):
                img.putpixel((x, y), 220)
    mid = grid_size // 2
    for d in range(-5, 6):
        img.putpixel((mid + d, mid + d), 240)
        img.putpixel((mid + d, mid - d), 240)
    return img
