"""Downsample to coarse pixel grid and quantize grayscale shades."""
from __future__ import annotations

from PIL import Image


def pixelize_gray(img: Image.Image, grid_size: int = 28, levels: int = 10) -> Image.Image:
    small = img.resize((grid_size, grid_size), Image.Resampling.BILINEAR)
    step = 255 / max(1, levels - 1)
    pixels = [int(round(round(p / step) * step)) for p in small.get_flattened_data()]
    out = Image.new("L", (grid_size, grid_size))
    out.putdata([max(0, min(255, v)) for v in pixels])
    return out
