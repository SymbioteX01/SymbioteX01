"""Boost contrast slightly so pixelated B&W avatars stay punchy at small sizes."""
from __future__ import annotations

from PIL import Image, ImageEnhance


def enhance_contrast(img: Image.Image, factor: float = 1.25) -> Image.Image:
    return ImageEnhance.Contrast(img).enhance(factor)
