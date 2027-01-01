"""Clean and truncate public commit headlines safely for the pixel monitor."""
from __future__ import annotations

import re

CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]+")


def sanitize_commit_subject(subject: str, max_chars: int = 64) -> str:
    clean = CONTROL_RE.sub(" ", subject).strip()
    clean = " ".join(clean.split())
    if not clean:
        return "update"
    if len(clean) <= max_chars:
        return clean
    return clean[: max_chars - 2].rstrip() + ".."
