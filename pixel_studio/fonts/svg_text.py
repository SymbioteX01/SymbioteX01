"""Render crisp, font-independent bitmap pixel text as merged SVG <path> elements."""
from __future__ import annotations

from pixel_studio.fonts.engine import measure_text
from pixel_studio.fonts.metrics import DEFAULT_TRACKING
from pixel_studio.fonts.registry import get_glyph


def pixel_text_svg_path(
    text: str,
    x: float,
    y: float,
    fill: str,
    scale: float = 2.0,
    tracking: int = DEFAULT_TRACKING,
    opacity: float | None = None,
) -> str:
    """Merge horizontal runs per glyph row into a compact crisp SVG path."""
    parts: list[str] = []
    cursor_x = x
    for ch in text:
        rows = get_glyph(ch)
        for ry, row in enumerate(rows):
            rx = 0
            while rx < len(row):
                if row[rx] == "#":
                    start = rx
                    while rx < len(row) and row[rx] == "#":
                        rx += 1
                    run_w = (rx - start) * scale
                    px = cursor_x + start * scale
                    py = y + ry * scale
                    parts.append(f"M{px:g},{py:g}h{run_w:g}v{scale:g}h-{run_w:g}z")
                else:
                    rx += 1
        cursor_x += (5 + tracking) * scale
    op = f' opacity="{opacity:g}"' if opacity is not None else ""
    d = "".join(parts)
    if not d:
        return ""
    return f'<path d="{d}" fill="{fill}" shape-rendering="crispEdges"{op}/>'


def pixel_text_width(text: str, scale: float = 2.0, tracking: int = DEFAULT_TRACKING) -> float:
    w, _ = measure_text(text, scale=1, tracking=tracking)
    return w * scale
