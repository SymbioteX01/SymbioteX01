"""Format public commit entries as crisp truncated git log --oneline lines."""
from __future__ import annotations

from pixel_studio.models import CommitEntry
from pixel_studio.utils import truncate_text


def build_terminal_lines(commits: list[CommitEntry], max_chars: int = 33) -> list[tuple[str, str]]:
    lines: list[tuple[str, str]] = [("prompt", "$ git log --oneline")]
    for entry in commits:
        raw = f"{entry.repo}: {entry.message}"
        lines.append(("commit", truncate_text(raw, max_chars=max_chars, ellipsis="..")))
    if len(lines) == 1:
        lines.append(("commit", "SymbioteX01: ready to ship"))
    return lines
