"""Pixel-font terminal section prompt ('> ABOUT', '> PROJECTS', '> ACTIVITY')."""
from __future__ import annotations

from pixel_studio.fonts.svg_text import pixel_text_svg_path, pixel_text_width
from pixel_studio.palette import Palette


def render_section_header(
    label: str,
    x: int,
    y: int,
    palette: Palette,
    scale: float = 2.0,
    rule_end_x: int | None = None,
) -> str:
    text = f"> {label.upper()}"
    accent = palette.dash("accent_green")
    path_el = pixel_text_svg_path(text, x=x, y=y, fill=accent, scale=scale, tracking=1)
    if rule_end_x is None:
        return path_el
    tw = pixel_text_width(text, scale=scale, tracking=1)
    rx0 = x + tw + 16
    ry = y + scale * 3.5
    line = (
        f'<line x1="{rx0:.1f}" y1="{ry:.1f}" x2="{rule_end_x}" y2="{ry:.1f}" '
        f'stroke="{palette.dash("divider")}" stroke-width="1" stroke-dasharray="5,5"/>'
    )
    return path_el + line
