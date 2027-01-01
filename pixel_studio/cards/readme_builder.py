"""Assemble the GitHub-compatible profile README.md markup."""
from __future__ import annotations

from pixel_studio.cards.caption_builder import build_caption_html
from pixel_studio.cards.footer_builder import build_footer_html
from pixel_studio.models import RepoInfo


def build_readme_markdown(
    profile_cfg: dict,
    featured_left: RepoInfo,
    featured_right: RepoInfo,
    city: str,
) -> str:
    username = profile_cfg["username"]
    weather_note = f"live weather in {city}" if city else "a night window"
    room_alt = (
        f"Animated pixel-art studio room for {username}: window showing {weather_note}, "
        "scrolling recent commits on the monitor, programming language books on the shelf, "
        "and a sleeping orange pixel cat on the wooden floor."
    )
    caption = build_caption_html(profile_cfg)
    footer = build_footer_html(username)
    return f"""<!-- Generated deterministically by pixel_studio/. Public GitHub data only. -->

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/room/pixel-room-still.png">
    <img src="assets/room/pixel-room.gif" alt="{room_alt}" width="100%">
  </picture>
</p>

{caption}

<p align="center">
  <img src="assets/cards/about.svg" alt="About {profile_cfg['display_name']} ({username})" width="100%">
</p>

<p align="center">
  <img src="assets/cards/metrics.svg" alt="Public GitHub metrics: commits, pull requests, stars, and best streak" width="100%">
</p>

<p align="center">
  <img src="assets/cards/projects-header.svg" alt="Projects" width="100%">
</p>

<p align="center">
  <a href="{featured_left.url}"><img src="assets/cards/project-left.svg" alt="{featured_left.name} — {featured_left.language}" width="49.2%"></a>
  <a href="{featured_right.url}"><img src="assets/cards/project-right.svg" alt="{featured_right.name} — {featured_right.language}" width="49.2%"></a>
</p>

<p align="center">
  <img src="assets/cards/activity.svg" alt="GitHub contribution heatmap and streak summary" width="100%">
</p>

{footer}
"""
