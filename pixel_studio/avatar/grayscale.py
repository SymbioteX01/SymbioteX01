"""Convert RGB image to clean monochrome luminance for the Pixel Studio frame."""
from __future__ import annotations

from PIL import Image


def to_grayscale(img: Image.Image) -> Image.Image:
    return img.convert("L")
