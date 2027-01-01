"""Render the right-column streak and yearly total stats inside ACTIVITY card."""
from __future__ import annotations

from pixel_studio.cards.escaping import esc
from pixel_studio.cards.theme import FONT_SANS
from pixel_studio.models import ProfileStats
from pixel_studio.palette import Palette
from pixel_studio.utils import format_with_commas


def render_activity_stats(stats: ProfileStats, palette: Palette, x: int = 590, y: int = 62) -> str:
    cur_label = "day" if stats.current_streak == 1 else "days"
    best_label = "day" if stats.best_streak == 1 else "days"
    rows = (
        ("CURRENT STREAK", f"{stats.current_streak} {cur_label}"),
        ("BEST STREAK", f"{stats.best_streak} {best_label}"),
        ("THIS YEAR", format_with_commas(stats.year_contributions)),
    )
    parts: list[str] = []
    for idx, (label, val) in enumerate(rows):
        ry = y + idx * 44
        parts.append(
            f'<text x="{x}" y="{ry}" font-family="{FONT_SANS}" font-size="10.5" '
            f'letter-spacing="0.8" fill="{palette.dash("text_muted")}">{esc(label)}</text>'
            f'<text x="{x}" y="{ry + 21}" font-family="{FONT_SANS}" font-size="18.5" '
            f'font-weight="700" fill="{palette.dash("text_primary")}">{esc(val)}</text>'
        )
    return "".join(parts)
