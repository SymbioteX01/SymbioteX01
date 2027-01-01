"""Render a single featured project card SVG matching the 2-column layout."""
from __future__ import annotations

from pixel_studio.cards.escaping import esc
from pixel_studio.cards.project_lang_badge import render_lang_badge
from pixel_studio.cards.project_stars import render_project_stars
from pixel_studio.cards.svg_base import panel_rect, wrap_svg
from pixel_studio.cards.theme import FONT_SANS, PROJECT_CARD_WIDTH
from pixel_studio.cards.truncate import wrap_description
from pixel_studio.icons.svg_icon import render_icon_svg
from pixel_studio.models import RepoInfo
from pixel_studio.palette import Palette


def render_project_card(repo: RepoInfo, meta: dict, palette: Palette) -> str:
    w, h = PROJECT_CARD_WIDTH, 138
    icon_svg = render_icon_svg(
        icon_name=meta.get("icon", "default_repo"),
        x=22,
        y=30,
        size=78,
        tile_bg=meta.get("tile_bg", "#1B3F6B"),
        tile_border=meta.get("tile_border", "#2B5B94"),
        fg_light=meta.get("fg_light", "#55A6FF"),
        fg_mid=meta.get("fg_mid", "#3178C6"),
    )
    desc_source = meta.get("short_desc") or repo.description or "Public repository by SymbioteX01."
    lines = wrap_description(desc_source, max_chars=40, max_lines=3)
    desc_els = "".join(
        f'<text x="120" y="{62 + idx * 17}" font-family="{FONT_SANS}" '
        f'font-size="12.5" fill="{palette.dash("text_secondary")}">{esc(line)}</text>'
        for idx, line in enumerate(lines)
    )
    parts = [
        panel_rect(w, h, palette),
        icon_svg,
        (
            f'<text x="120" y="40" font-family="{FONT_SANS}" font-size="16" '
            f'font-weight="700" fill="{palette.dash("text_primary")}">{esc(repo.name)}</text>'
        ),
        desc_els,
        render_project_stars(repo.stars, x=120, y=109, palette=palette),
        render_lang_badge(repo.language, right_x=w - 22, y=104, palette=palette),
    ]
    return wrap_svg(
        w,
        h,
        "".join(parts),
        title=f"{repo.name} — {repo.language} ({repo.stars} stars)",
        desc=desc_source,
    )
