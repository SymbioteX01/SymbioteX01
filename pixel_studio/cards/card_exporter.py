"""Write all dashboard SVG cards to assets/cards/."""
from __future__ import annotations

from pathlib import Path

from pixel_studio.cards.about_card import render_about_card
from pixel_studio.cards.activity_card import render_activity_card
from pixel_studio.cards.metrics_card import render_metrics_card
from pixel_studio.cards.project_card import render_project_card
from pixel_studio.cards.projects_header import render_projects_header
from pixel_studio.models import RepoInfo, TelemetrySnapshot
from pixel_studio.palette import Palette


def export_all_cards(
    out_dir: Path,
    snapshot: TelemetrySnapshot,
    profile_cfg: dict,
    projects_meta: dict,
    palette: Palette,
    featured_left: RepoInfo,
    featured_right: RepoInfo,
    avatar_path: Path | None = None,
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    hm = profile_cfg.get("heatmap", {})
    files = {
        "about.svg": render_about_card(snapshot, profile_cfg, palette, avatar_path=avatar_path),
        "metrics.svg": render_metrics_card(snapshot, palette),
        "projects-header.svg": render_projects_header(palette),
        "project-left.svg": render_project_card(
            featured_left, projects_meta.get(featured_left.name, {}), palette
        ),
        "project-right.svg": render_project_card(
            featured_right, projects_meta.get(featured_right.name, {}), palette
        ),
        "activity.svg": render_activity_card(
            snapshot,
            palette,
            weeks=int(hm.get("weeks", 28)),
            cell=int(hm.get("cell_size", 14)),
            gap=int(hm.get("cell_gap", 4)),
        ),
    }
    written: list[Path] = []
    for name, content in files.items():
        target = out_dir / name
        target.write_text(content, encoding="utf-8", newline="\n")
        written.append(target)
    return written
