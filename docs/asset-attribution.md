# Asset Attribution & Verification Notes

## Theme & Non-Affiliation Notice

This profile (`SymbioteX01 — The Night's Watch`) is an original, fan-inspired dark-fantasy developer experience created for **Ayush Amol Navale**.

- **Not affiliated with HBO, Warner Bros. Discovery, or *Game of Thrones*.**
- No official HBO logos, promotional posters, copyrighted screenshots, character likenesses, or protected production assets are used.
- Every environment backdrop is an **original AI-generated dark-fantasy illustration** commissioned specifically for this repository and animated procedurally via Python, OpenCV, NumPy, and Pillow (`scripts/nights_watch/build_media.py`).

## Animated Scene Assets (WebP)

| Asset | Purpose | Motion Pipeline |
|---|---|---|
| `assets/hero/hero-beyond-the-wall.webp` | Opening Wall & Castle Black hero (+ `hero-still.webp` reduced-motion fallback) | Camera push, drifting storm clouds, mist, detected torch flicker, 6 flapping ravens, layered snow, Cinzel title glow |
| `assets/hero/oath-throne.webp` | Oath of the Watcher throne hall | Moonlight shafts, brazier flicker, embers, floating dust motes, creeping hall mist |
| `assets/hero/castle-black-intro.webp` | Castle Black courtyard introduction | Localized brazier flicker, rising embers, rolling Wall fog, snowfall |
| `assets/technologies/armoury-forge.webp` | Night's Watch Armoury & forge | Hearth fire flicker, sparks, arrow-slit moonlight rays, dust motes |
| `assets/projects/cybersentinel-wall.webp` | CyberSentinel Edge — The Wall's Defence System | Parapet fire beacons, wind-driven snow streaks, glacial fissure shimmer, flying ravens |
| `assets/projects/medilens-citadel.webp` | MediLens AI+ — The Maesters' Archive | Candlelight flicker, golden dust motes, moonlight beams, mist |
| `assets/projects/netpulse-rookery.webp` | NetPulse — Signal Watchtower & Ravens | Sequential watchtower beacon pulses, 3 flapping ravens, valley fog, snowfall |
| `assets/projects/ayushverse-great-hall.webp` | Ayushverse — The Great Hall & Council | Chandelier & fireplace flicker, drifting hearth embers, moonlight beams |
| `assets/projects/airscope-observatory.webp` | AirScope Lab — Northern Wind Observatory | Flowing ice-blue aurora ribbons, fjord mist, torch flicker |
| `assets/projects/glucoguard-apothecary.webp` | GlucoGuard-T1D — Apothecary Ledger | Macro crop of original Citadel library folio & vial graded with cool teal luminescence, drifting motes, mist |
| `assets/archives/dragonstone-archives.webp` | Dragonstone Royal Archives | Articulated soaring winged dragons, rolling clouds, distant lightning pulse, flickering torches |
| `assets/contributions/war-records-chamber.webp` | Carved Stone Map Chamber | Hanging brazier flicker, sequential cartographic beacon nodes, sea mist |
| `assets/contributions/winterfell-night.webp` | Winterfell & Weirwood Grove | Keep window glow, drifting mist, falling snow, flying ravens |
| `assets/hero/closing-gates.webp` | Gates of Castle Black closing scene | Inviting zoom push, twin brazier flicker, rising sparks, moonlit mist, snowfall |

## Vector Assets (SVG)

All SVGs are self-contained (`scripts/nights_watch/build_svgs.py`) with zero external fetches, zero `<script>`, zero `<foreignObject>`, and zero embedded raster `data:image` URIs:

- `assets/terminal/watchtower-terminal.svg` — SMIL clip-rect typing animation + CSS blink/scanline.
- `assets/graphics/nw-divider.svg` — Engraved Night's Watch section separator.
- `assets/technologies/watchers-arsenal.svg` — Custom geometric vector emblems for 23 verified technologies.
- `assets/archives/royal-archives.svg` — Illuminated seal cards for verified certificates cross-checked against `ayushverse/assets/certificates/`.
- `assets/contributions/war-records.svg` — Live public GitHub telemetry card computed from `data/telemetry.json` and `data/graphql_summary.json`.
- `assets/contributions/lands-beyond-the-wall.svg` — 3D isometric contribution terrain computed directly from every day in `data/telemetry.json`.
- `assets/animations/watch-crawler-dark.svg` & `watch-crawler-light.svg` — Night's Watch obsidian-to-ice-blue re-skinned output of [`Platane/snk`](https://github.com/Platane/snk) generated from real public GitHub contributions.
- `assets/hero/seal-*.svg` & `assets/hero/closing-crest.svg` — Medieval wax-seal links and closing crest.

## Typography

- **Cinzel** (Regular, SemiBold, Bold) — Google Fonts / SIL Open Font License (OFL) — bundled locally in `scripts/fonts/` for rasterized WebP title rendering.
- **Instrument Serif** (Italic) — SIL OFL — preserved from the repository's existing font bundle (`scripts/fonts/OFL-InstrumentSerif.txt`).

## Truthfulness & Omissions

- **No invented statistics or third-party stat cards.** All counts come directly from `SymbioteX01`'s live GitHub REST & GraphQL API snapshot (`data/telemetry.json` & `data/graphql_summary.json`).
- **Campus Club Hub** was omitted because no matching public repository exists under `github.com/SymbioteX01`.
- **LinkedIn** was omitted because no verified LinkedIn profile URL was present in the GitHub profile, repository READMEs, or `ayushverse`.
- **Legacy assets** from the prior Symbiote vector identity remain preserved inside `assets/banner/`, `assets/motion/`, `assets/logo/`, `assets/projects/*.svg`, and `scripts/animation/`.
