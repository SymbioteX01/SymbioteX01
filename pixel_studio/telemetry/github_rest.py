"""Normalize public GitHub GraphQL payloads into TelemetrySnapshot."""
from __future__ import annotations

from datetime import datetime, timezone

from pixel_studio.models import (
    CalendarDay,
    ProfileStats,
    RepoInfo,
    TelemetrySnapshot,
    WeatherState,
)
from pixel_studio.telemetry.commit_picker import pick_recent_commits
from pixel_studio.telemetry.language_stats import aggregate_languages
from pixel_studio.telemetry.streak_calc import compute_streaks


def parse_graphql_snapshot(payload: dict, weather: WeatherState, exclude_repo: str = "SymbioteX01") -> TelemetrySnapshot:
    u = payload["data"]["user"]
    repos_raw = u["repositories"]["nodes"]
    cc = u["contributionsCollection"]
    days = [
        CalendarDay(date=d["date"], count=int(d["contributionCount"]))
        for w in cc["contributionCalendar"]["weeks"]
        for d in w["contributionDays"]
    ]
    current_streak, best_streak = compute_streaks(days)
    repos = [
        RepoInfo(
            name=r["name"],
            description=r.get("description") or "",
            stars=int(r.get("stargazerCount", 0)),
            language=(r.get("primaryLanguage") or {}).get("name") or "Code",
            url=r["url"],
        )
        for r in sorted(repos_raw, key=lambda item: (-int(item.get("stargazerCount", 0)), item["name"]))
    ]
    stats = ProfileStats(
        commits=int(cc["totalCommitContributions"]),
        pull_requests=int(u["pullRequests"]["totalCount"]),
        stars=sum(r.stars for r in repos),
        best_streak=best_streak,
        current_streak=current_streak,
        year_contributions=int(cc["contributionCalendar"]["totalContributions"]),
    )
    return TelemetrySnapshot(
        generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        source="github-graphql-public",
        login=u["login"],
        name=u.get("name") or u["login"],
        followers=int(u["followers"]["totalCount"]),
        public_repos=int(u["repositories"]["totalCount"]),
        stats=stats,
        languages=aggregate_languages(repos_raw),
        recent_commits=pick_recent_commits(repos_raw, exclude_repo=exclude_repo),
        repositories=repos,
        calendar_days=days,
        weather=weather,
    )
