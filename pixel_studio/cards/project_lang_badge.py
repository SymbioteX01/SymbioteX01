"""Render compact colored language square badge and label."""
from __future__ import annotations

from pixel_studio.cards.escaping import esc
from pixel_studio.cards.theme import FONT_SANS
from pixel_studio.config import load_languages
from pixel_studio.palette import Palette


def render_lang_badge(language: str, right_x: int, y: int, palette: Palette) -> str:
    langs = load_languages()
    meta = langs.get(language, langs["Default"])
    abbr = meta["abbr"]
    bg = meta["color"]
    fg = meta["badge_text"]
    text_w = max(46, len(language) * 7.2)
    bx = right_x - text_w - 24
    return (
        f'<rect x="{bx:.1f}" y="{y}" width="17" height="17" rx="3" fill="{bg}"/>'
        f'<text x="{bx + 8.5:.1f}" y="{y + 12}" text-anchor="middle" '
        f'font-family="{FONT_SANS}" font-size="9" font-weight="700" fill="{fg}">{esc(abbr)}</text>'
        f'<text x="{bx + 23:.1f}" y="{y + 12.5}" font-family="{FONT_SANS}" '
        f'font-size="12" fill="{palette.dash("text_secondary")}">{esc(language)}</text>'
    )
