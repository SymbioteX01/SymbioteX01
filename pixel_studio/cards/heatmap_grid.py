"""Render the chunky 28x7 rounded-square contribution heatmap grid."""
from __future__ import annotations

from pixel_studio.cards.heatmap_scale import contribution_level, level_color
from pixel_studio.models import CalendarDay
from pixel_studio.palette import Palette


def render_heatmap_grid(
    days: list[CalendarDay],
    palette: Palette,
    x: int = 34,
    y: int = 58,
    weeks: int = 28,
    cell: int = 14,
    gap: int = 4,
) -> str:
    total_cells = weeks * 7
    trimmed = days[-total_cells:]
    pad_needed = total_cells - len(trimmed)
    padded = [CalendarDay(date="", count=0)] * pad_needed + list(trimmed)

    parts: list[str] = []
    for col in range(weeks):
        for row in range(7):
            idx = col * 7 + row
            item = padded[idx]
            fill = level_color(contribution_level(item.count), palette)
            cx = x + col * (cell + gap)
            cy = y + row * (cell + gap)
            parts.append(
                f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}"/>'
            )
    return "".join(parts)
