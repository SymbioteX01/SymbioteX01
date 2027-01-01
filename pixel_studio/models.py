"""Typed data containers shared across pixel_studio modules."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RepoInfo:
    name: str
    description: str
    stars: int
    language: str
    url: str


@dataclass(frozen=True)
class CommitEntry:
    date: str
    repo: str
    message: str


@dataclass(frozen=True)
class LanguageEntry:
    name: str
    bytes: int
    color: str


@dataclass(frozen=True)
class WeatherState:
    mode: str
    city: str
    weather_code: int
    is_day: bool
    temperature_c: float | None = None
    observed_at: str = ""
    source: str = "fallback"


@dataclass(frozen=True)
class ProfileStats:
    commits: int
    pull_requests: int
    stars: int
    best_streak: int
    current_streak: int
    year_contributions: int


@dataclass(frozen=True)
class CalendarDay:
    date: str
    count: int


@dataclass(frozen=True)
class TelemetrySnapshot:
    generated_at: str
    source: str
    login: str
    name: str
    followers: int
    public_repos: int
    stats: ProfileStats
    languages: list[LanguageEntry] = field(default_factory=list)
    recent_commits: list[CommitEntry] = field(default_factory=list)
    repositories: list[RepoInfo] = field(default_factory=list)
    calendar_days: list[CalendarDay] = field(default_factory=list)
    weather: WeatherState = field(
        default_factory=lambda: WeatherState(
            mode="clear_night",
            city="",
            weather_code=0,
            is_day=False,
        )
    )
