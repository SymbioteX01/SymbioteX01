"""Format muted metadata line inside the ABOUT card."""
from __future__ import annotations

from pixel_studio.models import TelemetrySnapshot


def format_about_meta(snapshot: TelemetrySnapshot, city: str, category: str) -> str:
    parts: list[str] = []
    if city:
        parts.append(city)
    if category:
        parts.append(category)
    fol_word = "follower" if snapshot.followers == 1 else "followers"
    repo_word = "repository" if snapshot.public_repos == 1 else "repositories"
    star_word = "star" if snapshot.stats.stars == 1 else "stars"
    parts.append(f"{snapshot.followers} {fol_word}")
    parts.append(f"{snapshot.public_repos} {repo_word}")
    parts.append(f"★ {snapshot.stats.stars} {star_word}")
    return " · ".join(parts)
