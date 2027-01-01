"""Load avatar image safely from local disk."""
from __future__ import annotations

from pathlib import Path

from PIL import Image


def load_avatar_image(path: Path) -> Image.Image:
    return Image.open(path).convert("RGB")
