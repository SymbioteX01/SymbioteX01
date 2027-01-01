"""Crisp nearest-neighbor integer scaling for pixel artwork."""
from __future__ import annotations

from PIL import Image


def scale_nearest(img: Image.Image, factor: int) -> Image.Image:
    if factor <= 0:
        raise ValueError("Scale factor must be >= 1")
    if factor == 1:
        return img.copy()
    return img.resize((img.width * factor, img.height * factor), Image.Resampling.NEAREST)
