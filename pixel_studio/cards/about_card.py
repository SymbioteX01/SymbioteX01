"""Render the '> ABOUT' dark profile card SVG."""
from __future__ import annotations

from pathlib import Path

from pixel_studio.cards.about_avatar_frame import render_about_avatar
from pixel_studio.cards.about_meta import format_about_meta
from pixel_studio.cards.escaping import esc
from pixel_studio.cards.section_header import render_section_header
from pixel_studio.cards.svg_base import panel_rect, wrap_svg
from pixel_studio.cards.theme import CARD_WIDTH, FONT_MONO, FONT_SANS
from pixel_studio.models import TelemetrySnapshot
from pixel_studio.palette import Palette


def render_about_card(
    snapshot: TelemetrySnapshot,
    profile_cfg: dict,
    palette: Palette,
    avatar_path: Path | None = None,
) -> str:
    w, h = CARD_WIDTH, 178
    city = profile_cfg.get("location", {}).get("label", "")
    category = profile_cfg.get("category", "")
    display_name = profile_cfg.get("display_name") or snapshot.name or snapshot.login
    bio1 = profile_cfg.get("bio_line_1", "")
    bio2 = profile_cfg.get("bio_line_2", "")
    meta_line = format_about_meta(snapshot, city=city, category=category)

    parts = [
        panel_rect(w, h, palette),
        render_section_header("ABOUT", x=34, y=28, palette=palette, scale=2.0),
        (
            f'<text x="34" y="80" font-family="{FONT_SANS}" font-size="25" '
            f'font-weight="700" fill="{palette.dash("text_primary")}">{esc(display_name)}</text>'
        ),
        (
            f'<text x="34" y="108" font-family="{FONT_SANS}" font-size="14.5" '
            f'fill="{palette.dash("text_secondary")}">{esc(bio1)}</text>'
        ),
        (
            f'<text x="34" y="128" font-family="{FONT_SANS}" font-size="14.5" '
            f'fill="{palette.dash("text_secondary")}">{esc(bio2)}</text>'
        ),
        (
            f'<text x="34" y="154" font-family="{FONT_MONO}" font-size="12" '
            f'fill="{palette.dash("text_muted")}">{esc(meta_line)}</text>'
        ),
        render_about_avatar(avatar_path, x=742, y=40, size=98),
    ]
    return wrap_svg(
        w,
        h,
        "".join(parts),
        title=f"About {display_name} ({snapshot.login})",
        desc=f"{bio1} {bio2}".strip(),
    )
