# Architecture

The profile README is generated deterministically in pure Python (`pixel_studio/`) with Pillow as the only runtime dependency.

## Pipeline
1. `scripts/fetch_telemetry.py` fetches public GitHub metrics, language bytes, recent non-profile commits, and optional Open-Meteo weather into `data/telemetry.json`.
2. `scripts/build_room.py` renders the 320×136 logical pixel room, scales nearest-neighbor 3× (`960×408`), overlays smoothly scrolling terminal commit lines, and exports `assets/room/pixel-room.gif`, `pixel-room-still.png`, and weather preview stills.
3. `scripts/build_cards.py` outputs six font-independent, accessible SVG cards (`about.svg`, `metrics.svg`, `projects-header.svg`, `project-left.svg`, `project-right.svg`, `activity.svg`).
4. `scripts/build_readme.py` generates `README.md` (pure GitHub-compatible Markdown/HTML with reduced-motion `<picture>` fallback) and `docs/preview.html`.
5. `scripts/validate_assets.py` verifies XML validity, GIF payload budget, telemetry invariants, and zero embedded `<script>` tags.
