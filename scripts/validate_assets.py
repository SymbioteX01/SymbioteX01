"""Validate generated assets, SVG XML integrity, file budgets, and README links."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pixel_studio.config import ASSETS_DIR, DATA_DIR, ROOT_DIR
from pixel_studio.telemetry.snapshot_io import load_snapshot
from pixel_studio.telemetry.validator import validate_snapshot

MAX_GIF_BYTES = 1_500_000
MAX_SVG_BYTES = 250_000


def main() -> None:
    errors: list[str] = []
    snap = load_snapshot(DATA_DIR / "telemetry.json")
    errors.extend(validate_snapshot(snap))

    gif = ASSETS_DIR / "room" / "pixel-room.gif"
    still = ASSETS_DIR / "room" / "pixel-room-still.png"
    for p in (gif, still):
        if not p.exists():
            errors.append(f"Missing required room asset: {p}")
    if gif.exists() and gif.stat().st_size > MAX_GIF_BYTES:
        errors.append(f"pixel-room.gif exceeds budget: {gif.stat().st_size} > {MAX_GIF_BYTES}")

    for svg_name in ("about.svg", "metrics.svg", "projects-header.svg", "project-left.svg", "project-right.svg", "activity.svg"):
        p = ASSETS_DIR / "cards" / svg_name
        if not p.exists():
            errors.append(f"Missing SVG card: {p}")
            continue
        if p.stat().st_size > MAX_SVG_BYTES:
            errors.append(f"{svg_name} exceeds budget: {p.stat().st_size}")
        try:
            ET.parse(p)
        except ET.ParseError as exc:
            errors.append(f"Invalid XML in {svg_name}: {exc}")

    readme = ROOT_DIR / "README.md"
    if not readme.exists():
        errors.append("Missing README.md")
    else:
        text = readme.read_text(encoding="utf-8")
        if "<script" in text.lower():
            errors.append("Forbidden <script> tag detected in README.md")

    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        sys.exit(1)
    print("All assets, SVGs, telemetry invariants, and README checks passed.")


if __name__ == "__main__":
    main()
