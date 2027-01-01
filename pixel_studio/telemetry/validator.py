"""Validate telemetry snapshot invariants before rendering public assets."""
from __future__ import annotations

from pixel_studio.models import TelemetrySnapshot
from pixel_studio.telemetry.weather_codes import VALID_MODES


def validate_snapshot(snapshot: TelemetrySnapshot) -> list[str]:
    errors: list[str] = []
    if not snapshot.login:
        errors.append("Missing GitHub login")
    if snapshot.stats.commits < 0:
        errors.append("Negative commits count")
    if snapshot.stats.stars < 0:
        errors.append("Negative stars count")
    if snapshot.stats.best_streak < snapshot.stats.current_streak:
        errors.append("best_streak cannot be lower than current_streak")
    if snapshot.weather.mode not in VALID_MODES:
        errors.append(f"Unsupported weather mode: {snapshot.weather.mode}")
    return errors
