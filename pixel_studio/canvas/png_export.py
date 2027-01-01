"""Deterministic PNG exporter preserving crisp pixel edges."""
from __future__ import annotations

from pathlib import Path

from PIL import Image


def save_png(img: Image.Image, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(path, format="PNG", optimize=True)
    return path
