"""Render the '> PROJECTS' section header SVG with dashed divider line."""
from __future__ import annotations

from pixel_studio.cards.section_header import render_section_header
from pixel_studio.cards.svg_base import wrap_svg
from pixel_studio.cards.theme import CARD_WIDTH
from pixel_studio.palette import Palette


def render_projects_header(palette: Palette) -> str:
    w, h = CARD_WIDTH, 34
    inner = render_section_header("PROJECTS", x=6, y=8, palette=palette, scale=2.7, rule_end_x=w - 6)
    return wrap_svg(w, h, inner, title="Featured projects")
