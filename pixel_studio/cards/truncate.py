"""Line wrapping and clipping helpers tuned for dashboard cards."""
from __future__ import annotations

from pixel_studio.utils import truncate_text, wrap_text


def wrap_description(text: str, max_chars: int = 38, max_lines: int = 3) -> list[str]:
    return wrap_text(text.strip(), max_chars=max_chars, max_lines=max_lines)


def clip_single_line(text: str, max_chars: int = 72) -> str:
    return truncate_text(text.strip(), max_chars=max_chars)
