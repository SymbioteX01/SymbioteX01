"""Fetch live current weather from keyless Open-Meteo API with safe fallback."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request

from pixel_studio.models import WeatherState
from pixel_studio.room.weather.resolver import resolve_weather_mode


def fetch_weather(
    city: str,
    latitude: float,
    longitude: float,
    timezone_name: str = "Asia/Kolkata",
    timeout: int = 10,
) -> WeatherState:
    params = urllib.parse.urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "weather_code,is_day,temperature_2m",
            "timezone": timezone_name,
        }
    )
    url = f"https://api.open-meteo.com/v1/forecast?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "SymbioteX01-PixelStudio/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    cur = payload.get("current", {})
    code = int(cur.get("weather_code", 0))
    is_day = bool(cur.get("is_day", 0))
    temp = cur.get("temperature_2m")
    mode = resolve_weather_mode(code, is_day)
    return WeatherState(
        mode=mode,
        city=city,
        weather_code=code,
        is_day=is_day,
        temperature_c=float(temp) if temp is not None else None,
        observed_at=str(cur.get("time", "")),
        source="open-meteo",
    )
