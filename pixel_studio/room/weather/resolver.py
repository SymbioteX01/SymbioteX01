"""Map Open-Meteo WMO weather codes and day/night flag to room window modes."""
from __future__ import annotations


def resolve_weather_mode(weather_code: int, is_day: bool) -> str:
    if weather_code in (95, 96, 99):
        return "storm"
    if weather_code in (71, 73, 75, 77, 85, 86):
        return "snow"
    if weather_code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "rain"
    if weather_code in (45, 48):
        return "fog"
    if weather_code in (2, 3):
        return "cloudy"
    if weather_code in (0, 1):
        return "clear_day" if is_day else "clear_night"
    return "clear_day" if is_day else "clear_night"
