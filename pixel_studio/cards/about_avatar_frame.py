"""Compose the right-aligned pixelated B&W avatar inside the ABOUT card."""
from __future__ import annotations

from pathlib import Path

from pixel_studio.avatar.svg_grid import build_avatar_svg_group


def render_about_avatar(avatar_path: Path | None, x: int = 744, y: int = 38, size: int = 98) -> str:
    return build_avatar_svg_group(avatar_path, x=x, y=y, size=size, grid_size=28)
