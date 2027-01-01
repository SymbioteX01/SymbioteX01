"""Validate weather mode labels and descriptions."""
from __future__ import annotations

VALID_MODES = frozenset({"clear_night", "clear_day", "cloudy", "rain", "snow", "fog", "storm"})


def clamp_weather_mode(mode: str) -> str:
    return mode if mode in VALID_MODES else "clear_night"
