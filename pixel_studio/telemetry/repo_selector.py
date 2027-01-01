"""Select two featured public repositories for the dashboard card pair."""
from __future__ import annotations

from pixel_studio.models import RepoInfo


def select_featured_repos(
    repositories: list[RepoInfo],
    preferred: list[str],
    exclude_name: str = "SymbioteX01",
) -> tuple[RepoInfo, RepoInfo]:
    by_name = {r.name: r for r in repositories if r.name != exclude_name}
    picked: list[RepoInfo] = []
    for name in preferred:
        if name in by_name and by_name[name] not in picked:
            picked.append(by_name[name])
    if len(picked) < 2:
        ranked = sorted(by_name.values(), key=lambda r: (-r.stars, r.name))
        for repo in ranked:
            if repo not in picked:
                picked.append(repo)
            if len(picked) == 2:
                break
    if len(picked) < 2:
        fallback = RepoInfo(
            name=exclude_name,
            description="GitHub profile repository",
            stars=0,
            language="Python",
            url=f"https://github.com/{exclude_name}/{exclude_name}",
        )
        while len(picked) < 2:
            picked.append(fallback)
    return picked[0], picked[1]
