"""Filesystem helpers for deterministic asset builds."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def write(rel: str, text: str) -> Path:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return path


def size_kb(rel: str) -> float:
    return (ROOT / rel).stat().st_size / 1024
