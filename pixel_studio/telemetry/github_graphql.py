"""Call GitHub GraphQL API using stdlib urllib and environment token."""
from __future__ import annotations

import json
import os
import urllib.request

from pixel_studio.telemetry.queries import PUBLIC_PROFILE_QUERY


def fetch_profile_graphql(login: str, token: str | None = None, timeout: int = 20) -> dict:
    tok = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not tok:
        raise RuntimeError("GITHUB_TOKEN is required for GraphQL telemetry refresh")
    body = json.dumps({"query": PUBLIC_PROFILE_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {tok}",
            "Content-Type": "application/json",
            "User-Agent": "SymbioteX01-PixelStudio/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if payload.get("errors"):
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")
    return payload
