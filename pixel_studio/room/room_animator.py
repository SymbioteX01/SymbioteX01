"""Generate multi-frame seamless animated loops of the Pixel Studio room."""
from __future__ import annotations

from PIL import Image

from pixel_studio.models import CommitEntry, LanguageEntry
from pixel_studio.palette import Palette
from pixel_studio.room.constants import DEFAULT_SCALE
from pixel_studio.room.room_composer import render_room_frame


def render_room_frames(
    palette: Palette,
    nameplate_text: str,
    commits: list[CommitEntry],
    languages: list[LanguageEntry],
    weather_mode: str = "clear_night",
    frame_count: int = 32,
    hour: int = 12,
    minute: int = 0,
    scale: int = DEFAULT_SCALE,
    watermark: str = "SYMBIOTEX01",
    max_books: int = 5,
) -> list[Image.Image]:
    return [
        render_room_frame(
            palette=palette,
            nameplate_text=nameplate_text,
            commits=commits,
            languages=languages,
            weather_mode=weather_mode,
            frame=idx,
            total_frames=frame_count,
            hour=hour,
            minute=minute,
            scale=scale,
            watermark=watermark,
            max_books=max_books,
        )
        for idx in range(frame_count)
    ]
