"""Read and write data/telemetry.json deterministically."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from pixel_studio.models import (
    CalendarDay,
    CommitEntry,
    LanguageEntry,
    ProfileStats,
    RepoInfo,
    TelemetrySnapshot,
    WeatherState,
)


def save_snapshot(snapshot: TelemetrySnapshot, path: Path) -> None:
    payload = {
        "generated_at": snapshot.generated_at,
        "source": snapshot.source,
        "user": {
            "login": snapshot.login,
            "name": snapshot.name,
            "followers": snapshot.followers,
            "public_repos": snapshot.public_repos,
        },
        "stats": asdict(snapshot.stats),
        "languages": [asdict(x) for x in snapshot.languages],
        "recent_commits": [asdict(x) for x in snapshot.recent_commits],
        "repositories": [asdict(x) for x in snapshot.repositories],
        "calendar_days": [asdict(x) for x in snapshot.calendar_days],
        "weather": asdict(snapshot.weather),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")


def load_snapshot(path: Path) -> TelemetrySnapshot:
    data = json.loads(path.read_text(encoding="utf-8"))
    return TelemetrySnapshot(
        generated_at=data["generated_at"],
        source=data["source"],
        login=data["user"]["login"],
        name=data["user"]["name"],
        followers=int(data["user"]["followers"]),
        public_repos=int(data["user"]["public_repos"]),
        stats=ProfileStats(**data["stats"]),
        languages=[LanguageEntry(**x) for x in data.get("languages", [])],
        recent_commits=[CommitEntry(**x) for x in data.get("recent_commits", [])],
        repositories=[RepoInfo(**x) for x in data.get("repositories", [])],
        calendar_days=[CalendarDay(**x) for x in data.get("calendar_days", [])],
        weather=WeatherState(**data.get("weather", {})),
    )
