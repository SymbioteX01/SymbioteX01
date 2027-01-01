"""Render root README.md and local docs/preview.html."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pixel_studio.cards.preview_html import build_preview_html
from pixel_studio.cards.readme_builder import build_readme_markdown
from pixel_studio.config import DATA_DIR, ROOT_DIR, load_profile_config
from pixel_studio.telemetry.repo_selector import select_featured_repos
from pixel_studio.telemetry.snapshot_io import load_snapshot


def main() -> None:
    cfg = load_profile_config()
    snap = load_snapshot(DATA_DIR / "telemetry.json")
    left, right = select_featured_repos(snap.repositories, cfg.get("featured_repos", []), cfg["username"])
    city = cfg.get("location", {}).get("label", "") if cfg.get("location", {}).get("weather_enabled") else ""
    md = build_readme_markdown(cfg, left, right, city=city)
    readme_path = ROOT_DIR / "README.md"
    readme_path.write_text(md, encoding="utf-8", newline="\n")
    preview = build_preview_html(cfg, left, right, ROOT_DIR / "docs" / "preview.html")
    print(f"Wrote {readme_path} and {preview}")


if __name__ == "__main__":
    main()
