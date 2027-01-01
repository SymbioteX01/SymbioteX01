"""Load JSON configuration files from the repository data/ directory."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"


def load_json(name: str, base_dir: Path | None = None) -> dict[str, Any]:
    target = (base_dir or DATA_DIR) / name
    with target.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_profile_config() -> dict[str, Any]:
    return load_json("config.json")


def load_room_layout() -> dict[str, Any]:
    return load_json("room_layout.json")


def load_languages() -> dict[str, Any]:
    return load_json("languages.json")


def load_projects_meta() -> dict[str, Any]:
    return load_json("projects.json")


def load_weather_modes() -> dict[str, Any]:
    return load_json("weather_modes.json")
