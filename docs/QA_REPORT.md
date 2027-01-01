# Visual & Functional QA Report

## Reference Match Verification
- **Room banner**: First visual in `README.md`, 960×408 animated GIF (`assets/room/pixel-room.gif`, 743 KB) with reduced-motion PNG fallback (`assets/room/pixel-room-still.png`, 19.7 KB).
- **Layout fidelity**:
  - Left: 2×2 dark-framed window with wooden sill (live Pune weather via Open-Meteo — currently `clear_day`, auto-switching to `clear_night` moon & stars at night, plus `rain`/`snow`/`cloudy`/`fog`/`storm`), terracotta potted plant below.
  - Center: Cream pixel-font `SYMBIOTEX01` nameplate, yellow desk lamp with muted light cone, dark slate CRT monitor scrolling real public commit subjects (`$ git log --oneline`), wooden desk, white ceramic mug and dark office chair cleanly layered in front of the lower monitor edge.
  - Right: Analog wall clock reflecting local IST time, upper shelf holding 5 colored language books (`Python`, `TypeScript`, `JavaScript`, `HTML`, `CSS`), clean lower shelf, sleeping orange pixel cat with bobbing tail and floating `Z`.
- **Dashboard hierarchy**:
  1. One-line weather/monitor/shelf caption + `GitHub · Website · Email` links.
  2. `> ABOUT` card with `Ayush Amol Navale`, concise bio, verified metadata, and white-framed pixelated B&W avatar.
  3. 4-column pixel-numeral metric strip (`793 COMMITS`, `48 PULL REQS`, `27 STARS`, `18D BEST STREAK`).
  4. `> PROJECTS` dashed header + side-by-side clickable golden `SIGNALKAVACH` (`Python`) and blue `medilens-ai-plus` (`TypeScript`) cards (stack cleanly on 390px mobile viewport).
  5. `> ACTIVITY` card with 28×7 green contribution heatmap + `CURRENT STREAK 3 days`, `BEST STREAK 18 days`, `THIS YEAR 1,146`.
  6. Subdued Pixel Studio attribution footer.

## Known Differences vs Reel Video
- Official GitSkins **Pixel Studio** is a paid Pro template; this build is a 100% original procedural implementation inspired by its layout and palette, with zero scraped proprietary assets.
- All profile identity, metrics, commits, languages, avatar, and projects belong exclusively to `SymbioteX01`.
- Because `SymbioteX01` was created on `2026-11-02`, earlier columns of the 28-week heatmap honestly remain unlit (`0` contributions).

## Automated Checks
- `pytest`: 60 passed, 0 warnings.
- `python scripts/validate_assets.py`: All SVGs valid XML, GIF within 1.5 MB budget, zero `<script>` tags in `README.md`, telemetry invariants verified.
- Playwright visual captures: `docs/screenshots/desktop.png` (980px, 2×) and `docs/screenshots/mobile.png` (390px, 2×).
