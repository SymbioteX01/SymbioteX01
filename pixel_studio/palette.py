"""Typed accessors for the Pixel Studio room, weather, and dashboard palettes."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pixel_studio.config import load_json
from pixel_studio.utils import hex_to_rgb, hex_to_rgba


@dataclass(frozen=True)
class Palette:
    room: dict[str, str]
    weather: dict[str, str]
    dashboard: dict[str, str]

    def room_rgb(self, key: str) -> tuple[int, int, int]:
        return hex_to_rgb(self.room[key])

    def room_rgba(self, key: str, alpha: int = 255) -> tuple[int, int, int, int]:
        return hex_to_rgba(self.room[key], alpha)

    def weather_rgb(self, key: str) -> tuple[int, int, int]:
        return hex_to_rgb(self.weather[key])

    def weather_rgba(self, key: str, alpha: int = 255) -> tuple[int, int, int, int]:
        return hex_to_rgba(self.weather[key], alpha)

    def dash(self, key: str) -> str:
        return self.dashboard[key]


def load_palette(raw: dict[str, Any] | None = None) -> Palette:
    data = raw if raw is not None else load_json("palette.json")
    return Palette(
        room=dict(data["room"]),
        weather=dict(data["weather"]),
        dashboard=dict(data["dashboard"]),
    )
