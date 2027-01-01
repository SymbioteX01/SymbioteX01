"""Collect the newest safe public commit entries excluding the profile repo."""
from __future__ import annotations

from pixel_studio.models import CommitEntry
from pixel_studio.telemetry.commit_sanitizer import sanitize_commit_subject


def pick_recent_commits(repo_nodes: list[dict], exclude_repo: str = "", limit: int = 12) -> list[CommitEntry]:
    entries: list[CommitEntry] = []
    for repo in repo_nodes:
        rname = repo.get("name", "")
        if not rname or rname == exclude_repo:
            continue
        ref = repo.get("defaultBranchRef") or {}
        target = ref.get("target") or {}
        nodes = target.get("history", {}).get("nodes", [])
        for c in nodes:
            entries.append(
                CommitEntry(
                    date=c.get("committedDate", ""),
                    repo=rname,
                    message=sanitize_commit_subject(c.get("messageHeadline", "")),
                )
            )
    entries.sort(key=lambda item: item.date, reverse=True)
    return entries[:limit]
