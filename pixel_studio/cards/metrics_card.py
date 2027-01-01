"""Render the 4-column profile metrics strip SVG."""
from __future__ import annotations

from pixel_studio.cards.metric_column import render_metric_column
from pixel_studio.cards.metric_format import build_metric_items
from pixel_studio.cards.svg_base import panel_rect, wrap_svg
from pixel_studio.cards.theme import CARD_WIDTH
from pixel_studio.models import TelemetrySnapshot
from pixel_studio.palette import Palette


def render_metrics_card(snapshot: TelemetrySnapshot, palette: Palette) -> str:
    w, h = CARD_WIDTH, 96
    items = build_metric_items(snapshot.stats)
    col_w = (w - 68) // 4
    parts = [panel_rect(w, h, palette)]
    for idx, (val, lbl) in enumerate(items):
        parts.append(render_metric_column(val, lbl, x=34 + idx * col_w, y=24, palette=palette))
    summary = ", ".join(f"{val} {lbl.lower()}" for val, lbl in items)
    return wrap_svg(w, h, "".join(parts), title=f"GitHub metrics: {summary}")
