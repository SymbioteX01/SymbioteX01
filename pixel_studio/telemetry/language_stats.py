"""Aggregate public repository language byte totals sorted descending."""
from __future__ import annotations

from pixel_studio.models import LanguageEntry


def aggregate_languages(repo_nodes: list[dict], limit: int = 8) -> list[LanguageEntry]:
    totals: dict[str, tuple[int, str]] = {}
    for repo in repo_nodes:
        edges = repo.get("languages", {}).get("edges", [])
        for edge in edges:
            node = edge.get("node") or {}
            name = node.get("name")
            if not name:
                continue
            color = node.get("color") or "#6B7785"
            prev_bytes, _ = totals.get(name, (0, color))
            totals[name] = (prev_bytes + int(edge.get("size", 0)), color)
    ordered = sorted(totals.items(), key=lambda kv: (-kv[1][0], kv[0]))[:limit]
    return [LanguageEntry(name=k, bytes=v[0], color=v[1]) for k, v in ordered]
