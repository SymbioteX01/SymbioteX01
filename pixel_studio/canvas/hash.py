"""Deterministic frame digest helper for visual regression checks."""
from __future__ import annotations

import hashlib

from PIL import Image


def image_sha256(img: Image.Image) -> str:
    raw = img.convert("RGBA").tobytes()
    h = hashlib.sha256()
    h.update(f"{img.width}x{img.height}:".encode("ascii"))
    h.update(raw)
    return h.hexdigest()
