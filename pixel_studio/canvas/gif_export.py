"""Optimized adaptive-palette animated GIF exporter for pixel art."""
from __future__ import annotations

from pathlib import Path

from PIL import Image


def save_gif(
    frames: list[Image.Image],
    path: Path,
    duration_ms: int = 110,
    colors: int = 128,
) -> Path:
    if not frames:
        raise ValueError("Cannot export GIF with zero frames")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Build a shared palette from the first frame to prevent inter-frame shimmer
    base_rgb = frames[0].convert("RGB")
    palette_master = base_rgb.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    quantized = [
        f.convert("RGB").quantize(palette=palette_master, dither=Image.Dither.NONE)
        for f in frames
    ]
    quantized[0].save(
        path,
        format="GIF",
        save_all=True,
        append_images=quantized[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=2,
    )
    return path
