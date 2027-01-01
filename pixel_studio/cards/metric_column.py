"""Render one column with crisp pixel-font value and uppercase label."""
from __future__ import annotations

from pixel_studio.fonts.svg_text import pixel_text_svg_path
from pixel_studio.palette import Palette


def render_metric_column(value: str, label: str, x: int, y: int, palette: Palette) -> str:
    val_el = pixel_text_svg_path(
        value.upper(),
        x=x,
        y=y,
        fill=palette.dash("text_primary"),
        scale=4.0,
        tracking=1,
    )
    lbl_el = pixel_text_svg_path(
        label.upper(),
        x=x,
        y=y + 36,
        fill=palette.dash("text_muted"),
        scale=1.6,
        tracking=1,
    )
    return val_el + lbl_el
