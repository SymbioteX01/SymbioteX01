"""Render the '> ACTIVITY' contribution heatmap and streak summary card SVG."""
from __future__ import annotations

from pixel_studio.cards.activity_stats import render_activity_stats
from pixel_studio.cards.heatmap_grid import render_heatmap_grid
from pixel_studio.cards.section_header import render_section_header
from pixel_studio.cards.svg_base import panel_rect, wrap_svg
from pixel_studio.cards.theme import CARD_WIDTH
from pixel_studio.models import TelemetrySnapshot
from pixel_studio.palette import Palette


def render_activity_card(
    snapshot: TelemetrySnapshot,
    palette: Palette,
    weeks: int = 28,
    cell: int = 14,
    gap: int = 4,
) -> str:
    w, h = CARD_WIDTH, 206
    parts = [
        panel_rect(w, h, palette),
        render_section_header("ACTIVITY", x=34, y=26, palette=palette, scale=2.0),
        render_heatmap_grid(
            snapshot.calendar_days,
            palette,
            x=34,
            y=58,
            weeks=weeks,
            cell=cell,
            gap=gap,
        ),
        render_activity_stats(snapshot.stats, palette, x=578, y=70),
    ]
    return wrap_svg(
        w,
        h,
        "".join(parts),
        title=(
            f"Contribution activity: {snapshot.stats.year_contributions} this year, "
            f"current streak {snapshot.stats.current_streak} days, "
            f"best streak {snapshot.stats.best_streak} days"
        ),
    )
