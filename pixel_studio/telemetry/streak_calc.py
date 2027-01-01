"""Compute current and longest consecutive contribution streaks."""
from __future__ import annotations

from pixel_studio.models import CalendarDay


def compute_streaks(days: list[CalendarDay]) -> tuple[int, int]:
    best = 0
    running = 0
    for item in days:
        if item.count > 0:
            running += 1
            best = max(best, running)
        else:
            running = 0

    current = 0
    for item in reversed(days):
        if item.count > 0:
            current += 1
        elif current > 0:
            break
    return current, best
