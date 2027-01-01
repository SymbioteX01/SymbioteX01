"""Small deterministic fixture builder used by unit tests."""
from __future__ import annotations

from pixel_studio.models import (
    CalendarDay,
    CommitEntry,
    LanguageEntry,
    ProfileStats,
    RepoInfo,
    TelemetrySnapshot,
    WeatherState,
)


def make_test_snapshot(weather_mode: str = "clear_night") -> TelemetrySnapshot:
    days = [CalendarDay(date=f"2026-12-{i + 1:02d}", count=(i % 5) * 2) for i in range(28)]
    return TelemetrySnapshot(
        generated_at="2027-01-01T00:00:00Z",
        source="fixture",
        login="SymbioteX01",
        name="Symbiote X",
        followers=1,
        public_repos=2,
        stats=ProfileStats(
            commits=120,
            pull_requests=10,
            stars=4,
            best_streak=4,
            current_streak=3,
            year_contributions=200,
        ),
        languages=[
            LanguageEntry("Python", 1000, "#3572A5"),
            LanguageEntry("TypeScript", 800, "#3178C6"),
            LanguageEntry("JavaScript", 600, "#F1E05A"),
        ],
        recent_commits=[
            CommitEntry("2026-12-31T10:00:00Z", "SIGNALKAVACH", "feat: add risk engine"),
            CommitEntry("2026-12-30T10:00:00Z", "medilens-ai-plus", "fix: language parser"),
        ],
        repositories=[
            RepoInfo("SIGNALKAVACH", "Fraud prevention tool", 2, "Python", "https://github.com/SymbioteX01/SIGNALKAVACH"),
            RepoInfo("medilens-ai-plus", "Medical report helper", 2, "TypeScript", "https://github.com/SymbioteX01/medilens-ai-plus"),
        ],
        calendar_days=days,
        weather=WeatherState(mode=weather_mode, city="Pune", weather_code=0, is_day=(weather_mode == "clear_day")),
    )
