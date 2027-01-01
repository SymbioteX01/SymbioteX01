"""Orchestrate live GitHub + weather refresh with safe checked-in fallback."""
from __future__ import annotations

from pathlib import Path

from pixel_studio.config import DATA_DIR, load_profile_config
from pixel_studio.models import WeatherState
from pixel_studio.telemetry.github_graphql import fetch_profile_graphql
from pixel_studio.telemetry.github_rest import parse_graphql_snapshot
from pixel_studio.telemetry.snapshot_io import load_snapshot, save_snapshot
from pixel_studio.telemetry.weather_openmeteo import fetch_weather


def refresh_telemetry(out_path: Path | None = None) -> Path:
    cfg = load_profile_config()
    target = out_path or (DATA_DIR / "telemetry.json")
    existing = load_snapshot(target) if target.exists() else None
    loc = cfg.get("location", {})

    weather = existing.weather if existing else WeatherState("clear_night", "", 0, False)
    if loc.get("weather_enabled"):
        try:
            weather = fetch_weather(
                city=loc["label"],
                latitude=float(loc["latitude"]),
                longitude=float(loc["longitude"]),
                timezone_name=loc.get("timezone", "Asia/Kolkata"),
            )
        except Exception:
            pass

    try:
        raw = fetch_profile_graphql(cfg["username"])
        snap = parse_graphql_snapshot(raw, weather=weather, exclude_repo=cfg["username"])
        save_snapshot(snap, target)
    except Exception:
        if existing is not None:
            from dataclasses import replace

            save_snapshot(replace(existing, weather=weather), target)
        else:
            raise
    return target
