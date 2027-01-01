"""CLI entry point to refresh data/telemetry.json from GitHub + Open-Meteo."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pixel_studio.telemetry.cli import refresh_telemetry


def main() -> None:
    path = refresh_telemetry()
    print(f"Updated {path}")


if __name__ == "__main__":
    main()
