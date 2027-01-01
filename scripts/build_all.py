"""Run the complete deterministic room + card + README build pipeline."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_cards, build_readme, build_room


def main() -> None:
    build_room.main()
    build_cards.main()
    build_readme.main()


if __name__ == "__main__":
    main()
