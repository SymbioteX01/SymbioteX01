"""Format dashboard metric numerals matching the Pixel Studio bar."""
from __future__ import annotations

from pixel_studio.models import ProfileStats
from pixel_studio.utils import format_compact


def build_metric_items(stats: ProfileStats) -> list[tuple[str, str]]:
    return [
        (format_compact(stats.commits), "COMMITS"),
        (format_compact(stats.pull_requests), "PULL REQS"),
        (format_compact(stats.stars), "STARS"),
        (f"{stats.best_streak}D", "BEST STREAK"),
    ]
