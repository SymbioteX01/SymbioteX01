"""Small deterministic helpers used across renderers."""
from __future__ import annotations

import re


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    cleaned = value.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(ch * 2 for ch in cleaned)
    if len(cleaned) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        raise ValueError(f"Invalid hex color: {value!r}")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def hex_to_rgba(value: str, alpha: int = 255) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(value)
    return r, g, b, max(0, min(255, int(alpha)))


def clamp(val: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, val))


def format_compact(n: int) -> str:
    if n >= 1000:
        tenths = n / 1000.0
        if abs(tenths - round(tenths)) < 0.05:
            return f"{int(round(tenths))}K"
        return f"{tenths:.1f}K"
    return str(n)


def format_with_commas(n: int) -> str:
    return f"{int(n):,}"


def truncate_text(text: str, max_chars: int, ellipsis: str = "...") -> str:
    clean = " ".join(text.split())
    if len(clean) <= max_chars:
        return clean
    if max_chars <= len(ellipsis):
        return clean[:max_chars]
    return clean[: max_chars - len(ellipsis)].rstrip() + ellipsis


def wrap_text(text: str, max_chars: int, max_lines: int = 3) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    cur = words[0]
    for word in words[1:]:
        if len(cur) + 1 + len(word) <= max_chars:
            cur = f"{cur} {word}"
        else:
            lines.append(cur)
            cur = word
            if len(lines) == max_lines - 1:
                break
    used = sum(len(ln.split()) for ln in lines)
    rest = " ".join(words[used:])
    if rest:
        lines.append(truncate_text(rest, max_chars))
    return lines[:max_lines]
