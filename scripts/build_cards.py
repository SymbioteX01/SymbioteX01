"""Generate all six dark Pixel Studio dashboard SVG cards."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pixel_studio.cards.card_exporter import export_all_cards
from pixel_studio.config import ASSETS_DIR, DATA_DIR, load_profile_config, load_projects_meta
from pixel_studio.palette import load_palette
from pixel_studio.telemetry.repo_selector import select_featured_repos
from pixel_studio.telemetry.snapshot_io import load_snapshot


def main() -> None:
    cfg = load_profile_config()
    meta = load_projects_meta()
    palette = load_palette()
    snap = load_snapshot(DATA_DIR / "telemetry.json")
    left, right = select_featured_repos(snap.repositories, cfg.get("featured_repos", []), cfg["username"])
    avatar = DATA_DIR / "avatar_source.jpg"
    files = export_all_cards(
        out_dir=ASSETS_DIR / "cards",
        snapshot=snap,
        profile_cfg=cfg,
        projects_meta=meta,
        palette=palette,
        featured_left=left,
        featured_right=right,
        avatar_path=avatar if avatar.exists() else None,
    )
    for f in files:
        print(f"Wrote {f} ({f.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
