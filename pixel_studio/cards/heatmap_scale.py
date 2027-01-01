"""Map daily GitHub contribution counts to 5 discrete green heatmap levels."""
from __future__ import annotations

from pixel_studio.palette import Palette


def contribution_level(count: int) -> int:
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 6:
        return 2
    if count <= 14:
        return 3
    return 4


def level_color(level: int, palette: Palette) -> str:
    keys = ("heat_0", "heat_1", "heat_2", "heat_3", "heat_4")
    return palette.dash(keys[max(0, min(4, level))])
