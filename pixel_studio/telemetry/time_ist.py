"""Timezone-safe local hour and minute helper for the room wall clock."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone


def local_clock_hm(observed_at: str = "", offset_hours: float = 5.5) -> tuple[int, int]:
    if "T" in observed_at:
        try:
            time_part = observed_at.split("T", 1)[1][:5]
            hh, mm = time_part.split(":")
            return int(hh) % 24, int(mm) % 60
        except (ValueError, IndexError):
            pass
    tz = timezone(timedelta(hours=offset_hours))
    now = datetime.now(tz)
    return now.hour, now.minute
