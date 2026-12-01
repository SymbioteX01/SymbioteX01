#!/usr/bin/env python3
"""Refresh the public GitHub telemetry snapshot and render its SVG card.

The script deliberately uses public data only. In GitHub Actions, pass the
automatic token to use the GraphQL contribution calendar; locally, it falls
back to parsing the public contribution page. A checked-in snapshot keeps the
README readable when the network or rate limit is unavailable.

Usage:
    python scripts/telemetry.py
    python scripts/telemetry.py --offline
    python scripts/telemetry.py --user SymbioteX01 --no-render
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "telemetry.json"
USER = "SymbioteX01"
API = "https://api.github.com"
GRAPHQL = "https://api.github.com/graphql"
UA = "SYMBIOTEX-profile-telemetry/1.0"

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def _headers(extra: dict | None = None) -> dict:
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if extra:
        headers.update(extra)
    return headers


def _get_json(url: str, headers: dict | None = None) -> dict | list:
    request = urllib.request.Request(url, headers=headers or _headers())
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)


def _post_json(url: str, payload: dict) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=_headers({"Content-Type": "application/json"}),
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)


def _fetch_user(user: str) -> dict:
    profile = _get_json(f"{API}/users/{user}")
    repos = _get_json(f"{API}/users/{user}/repos?per_page=100&sort=pushed")
    clean_repos = []
    languages: dict[str, int] = {}
    language_failures = 0
    for repo in repos:
        if repo.get("fork"):
            continue
        language_data = {}
        try:
            language_data = _get_json(
                f"{API}/repos/{user}/{repo['name']}/languages"
            )
        except (urllib.error.URLError, TimeoutError, ValueError):
            language_failures += 1
        for name, value in language_data.items():
            languages[name] = languages.get(name, 0) + int(value)
        clean_repos.append(
            {
                "name": repo["name"],
                "description": repo.get("description") or "",
                "url": repo["html_url"],
                "homepage": repo.get("homepage") or "",
                "language": repo.get("language") or "",
                "stars": int(repo.get("stargazers_count") or 0),
                "forks": int(repo.get("forks_count") or 0),
                "pushed_at": repo.get("pushed_at") or "",
                "license": (repo.get("license") or {}).get("spdx_id") or "",
                "archived": bool(repo.get("archived")),
            }
        )
    return {
        "source": "github-rest",
        "user": user,
        "name": profile.get("name") or user,
        "public_repos": int(profile.get("public_repos") or len(clean_repos)),
        "followers": int(profile.get("followers") or 0),
        "following": int(profile.get("following") or 0),
        "profile_url": profile.get("html_url") or f"https://github.com/{user}",
        "repos": clean_repos,
        "languages": languages,
        "language_failures": language_failures,
    }


def _calendar_from_graphql(user: str) -> list[dict]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    data = _post_json(GRAPHQL, {"query": query, "variables": {"login": user}})
    if data.get("errors"):
        raise RuntimeError("GraphQL: " + "; ".join(e.get("message", "?") for e in data["errors"]))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = []
    for week in weeks:
        for day in week["contributionDays"]:
            days.append(
                {
                    "date": day["date"],
                    "count": int(day["contributionCount"]),
                    "level": LEVEL_MAP.get(day["contributionLevel"], 0),
                }
            )
    return days


def _calendar_from_html(user: str) -> list[dict]:
    url = f"https://github.com/users/{user}/contributions"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=45) as response:
        page = response.read().decode("utf-8", "replace")
    cell = re.compile(
        r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="([0-4])"[^>]*></td>\s*'
        r'<tool-tip[^>]*>(.*?)</tool-tip>',
        re.S,
    )
    days = []
    for date, level, tooltip in cell.findall(page):
        text = re.sub(r"<[^>]+>", "", tooltip)
        if text.startswith("No contributions"):
            count = 0
        else:
            match = re.match(r"(\d+)\s+contribution", text.strip())
            count = int(match.group(1)) if match else 0
        days.append({"date": date, "count": count, "level": int(level)})
    if not days:
        raise RuntimeError("could not find contribution cells in the public page")
    days.sort(key=lambda day: day["date"])
    return days


def _add_calendar(snapshot: dict, days: list[dict]) -> dict:
    if not days:
        raise RuntimeError("empty contribution calendar")
    total = sum(day["count"] for day in days)
    levels = {str(level): 0 for level in range(5)}
    for day in days:
        levels[str(day["level"])] += 1
    snapshot["calendar"] = days
    snapshot["contributions"] = total
    snapshot["active_days"] = sum(1 for day in days if day["count"] > 0)
    snapshot["tracked_days"] = len(days)
    snapshot["levels"] = levels
    snapshot["window"] = {"since": days[0]["date"], "until": days[-1]["date"]}
    return snapshot


def collect(user: str) -> dict:
    snapshot = _fetch_user(user)
    days = []
    if os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"):
        try:
            days = _calendar_from_graphql(user)
            snapshot["calendar_source"] = "graphql"
        except Exception as exc:  # pragma: no cover - environment dependent
            print(f"graphql calendar unavailable ({exc}); falling back to HTML", file=sys.stderr)
    if not days:
        days = _calendar_from_html(user)
        snapshot["calendar_source"] = "public-html"
    if snapshot.get("language_failures"):
        # The unauthenticated REST language endpoint is rate-limited more
        # aggressively than the rest of the API. Keep the last complete byte
        # totals rather than silently publishing a partial chart.
        try:
            cached = load_snapshot()
        except FileNotFoundError:
            cached = {}
        if cached.get("languages"):
            snapshot["languages"] = cached["languages"]
            snapshot["languages_source"] = "cached"
            print("partially rate-limited languages; kept cached byte totals",
                  file=sys.stderr)
    snapshot.pop("language_failures", None)
    snapshot = _add_calendar(snapshot, days)
    snapshot["generated_at"] = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    snapshot["scope"] = "public contributions only"
    return snapshot


def load_snapshot() -> dict:
    if not CACHE.exists():
        raise FileNotFoundError(f"{CACHE} does not exist; run without --offline")
    return json.loads(CACHE.read_text(encoding="utf-8"))


def save_snapshot(snapshot: dict) -> None:
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def summary(snapshot: dict) -> str:
    return (
        f"@{snapshot['user']} · {snapshot['contributions']} public contributions · "
        f"{snapshot['active_days']}/{snapshot['tracked_days']} active days · "
        f"{snapshot['public_repos']} public repos · "
        f"snapshot {snapshot['generated_at'][:10]}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", default=USER)
    parser.add_argument("--offline", action="store_true", help="reuse the checked-in snapshot")
    parser.add_argument("--no-render", action="store_true", help="only refresh data/telemetry.json")
    args = parser.parse_args(argv)

    if args.offline:
        snapshot = load_snapshot()
        print("using cached snapshot:", summary(snapshot))
    else:
        try:
            snapshot = collect(args.user)
            save_snapshot(snapshot)
            print("updated:", summary(snapshot))
        except Exception as exc:
            print(f"telemetry refresh failed: {exc}", file=sys.stderr)
            snapshot = load_snapshot()
            print("using cached snapshot:", summary(snapshot))

    if not args.no_render:
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from scripts.build.render_sections import build_telemetry

        build_telemetry(snapshot)
        print("rendered assets/graphics/telemetry.svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
