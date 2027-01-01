"""Validate 16x16 character matrices for pixel-art project icons."""
from __future__ import annotations

ICON_SIZE = 16


def validate_icon_grid(rows: tuple[str, ...]) -> None:
    if len(rows) != ICON_SIZE:
        raise ValueError(f"Expected {ICON_SIZE} rows, got {len(rows)}")
    for idx, row in enumerate(rows):
        if len(row) != ICON_SIZE:
            raise ValueError(f"Row {idx} expected width {ICON_SIZE}, got {len(row)}")
        for ch in row:
            if ch not in (".", "#", "+"):
                raise ValueError(f"Invalid pixel token {ch!r} in row {idx}")
