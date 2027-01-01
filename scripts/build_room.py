"""Generate animated pixel-room.gif, static fallback PNG, and weather previews."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pixel_studio.canvas.gif_export import save_gif
from pixel_studio.canvas.png_export import save_png
from pixel_studio.config import ASSETS_DIR, DATA_DIR, load_profile_config
from pixel_studio.palette import load_palette
from pixel_studio.room.room_animator import render_room_frames
from pixel_studio.room.room_composer import render_room_frame
from pixel_studio.telemetry.snapshot_io import load_snapshot
from pixel_studio.telemetry.time_ist import local_clock_hm


def main() -> None:
    cfg = load_profile_config()
    palette = load_palette()
    snap = load_snapshot(DATA_DIR / "telemetry.json")
    rc = cfg["room"]
    scale = int(rc["scale"])
    frame_count = int(rc["frame_count"])
    duration_ms = int(rc["frame_duration_ms"])
    hour, minute = local_clock_hm(snap.weather.observed_at)
    commits = snap.recent_commits[: int(rc["max_terminal_commits"])]
    out_dir = ASSETS_DIR / "room"

    frames = render_room_frames(
        palette=palette,
        nameplate_text=cfg["nameplate_text"],
        commits=commits,
        languages=snap.languages,
        weather_mode=snap.weather.mode,
        frame_count=frame_count,
        hour=hour,
        minute=minute,
        scale=scale,
        watermark=rc.get("watermark", "SYMBIOTEX01"),
        max_books=int(rc.get("max_books", 5)),
    )
    gif_path = save_gif(frames, out_dir / "pixel-room.gif", duration_ms=duration_ms, colors=128)
    still_path = save_png(frames[0], out_dir / "pixel-room-still.png")

    # Save static weather showcase previews (matching Reel frames 6-9)
    for mode, preview_hour in (
        ("clear_night", 22),
        ("clear_day", 14),
        ("rain", 18),
        ("snow", 20),
    ):
        img = render_room_frame(
            palette=palette,
            nameplate_text=cfg["nameplate_text"],
            commits=commits,
            languages=snap.languages,
            weather_mode=mode,
            frame=4,
            total_frames=frame_count,
            hour=preview_hour,
            minute=15,
            scale=scale,
            watermark=rc.get("watermark", "SYMBIOTEX01"),
            max_books=int(rc.get("max_books", 5)),
        )
        save_png(img, out_dir / f"weather-{mode}.png")

    print(f"Wrote {gif_path} ({gif_path.stat().st_size} bytes)")
    print(f"Wrote {still_path} ({still_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
