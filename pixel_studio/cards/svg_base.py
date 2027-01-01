"""Shared SVG document wrapper and rounded dark panel container."""
from __future__ import annotations

from pixel_studio.palette import Palette


def wrap_svg(width: int, height: int, body: str, title: str, desc: str = "") -> str:
    from pixel_studio.cards.escaping import esc

    desc_el = f"<desc>{esc(desc)}</desc>" if desc else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>{desc_el}"
        f"{body}</svg>\n"
    )


def panel_rect(width: int, height: int, palette: Palette, radius: int = 10) -> str:
    return (
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" '
        f'rx="{radius}" fill="{palette.dash("card_bg")}" '
        f'stroke="{palette.dash("card_border")}" stroke-width="1"/>'
    )
