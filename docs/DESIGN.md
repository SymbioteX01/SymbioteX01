# Design System

## Concept

SYMBIOTEX is a specimen dossier, not a dashboard. The profile should read like a recovered record of an organism that happens to write software: black stage, chrome anatomy, crimson signal, and a calm editorial voice around it.

The composition is deliberately asymmetric. The hero puts the wordmark and the human line on the left, the living sigil on the right, and keeps the footnotes small. The sections below alternate between dense technical diagrams and quiet typographic passages instead of stacking centred badges.

## Non-negotiables

- Pure black stage. Artwork must remain readable in both GitHub themes, so the visual assets carry their own black background.
- Verified content only. No invented followers, stars, streaks, achievements or proficiency scores.
- No runtime JavaScript. GitHub sanitises README HTML, so every hand-built animation uses SMIL and inline SVG attributes.
- No third-party stat cards or badge services. The telemetry card is generated from `data/telemetry.json`.
- No external fonts at runtime. Display lettering is converted to vector outlines at build time.
- Mobile first in practice: no wide layout tables, no tiny essential text, and every diagram has a text equivalent or a readable caption.

## Palette

Defined once in `scripts/build/palette.py`.

| Role | Token | Hex |
|---|---|---|
| Stage | `BLACK` | `#000000` |
| Panel | `PANEL` | `#08080A` |
| Border | `LINE` | `#232328` |
| Deep crimson | `DEEP` | `#8B0000` |
| Blood red | `RED` | `#E50914` |
| Hot signal | `HOT` | `#FF2A1A` |
| Metallic silver | `SILVER` | `#C0C0C0` |
| White highlight | `WHITE` | `#F7F8FA` |
| Dim label | `DIM` | `#6A6E76` |

Red is a signal, not a surface. Large fields stay black or near-black. Crimson is reserved for the slit, the pulse, the active cell, the single live link and the rare emphasis word.

## Type

| Use | Face | Treatment |
|---|---|---|
| Wordmark and project titles | Archivo variable | Width 114, weight 820, converted to paths |
| Editorial italic | Instrument Serif Italic | Converted to paths |
| Signature | Mrs Saint Delafield | Converted to paths |
| Interface labels and data | System monospace stack | Live SVG text, letter-spaced capitals |

The three display fonts are bundled under `scripts/fonts/` with their OFL licences. They are build-time inputs only. The generated SVGs contain outlines, so a visitor never downloads a font. Small labels intentionally use the viewer's monospace stack; this keeps them crisp, selectable in the SVG source, and cheap.

## Asset language

| Asset | Dimensions | Role |
|---|---|---|
| `assets/banner/hero.svg` | 1600 × 560 | Primary identity: chrome wordmark, serif line, living sigil |
| `assets/logo/symbiotex-sigil.svg` | 900 × 900 | Animated organism mark for reuse outside the README |
| `assets/logo/symbiotex-sigil-static.svg` | 900 × 900 | Static fallback for reduced-motion contexts and print |
| `assets/animations/signature.svg` | 1600 × 420 | Closing signature with a travelling chrome mask |
| `assets/animations/neural-field.svg` | 1600 × 380 | Editorial interlude and metaphor for the practice |
| `assets/graphics/divider.svg` | 1600 × 54 | Thin silver rule with a crimson nucleus |
| `assets/graphics/constellation.svg` | 1400 × 820 | 19 tools, 5 disciplines, one field map |
| `assets/projects/*.svg` | 1600 × 232 | Project specimen plates |
| `assets/graphics/telemetry.svg` | 1600 × 660 | Public contribution and language snapshot |
| `assets/animations/snake-*.svg` | 1200 × 280 fallback | Contribution crawler, refreshed by Action |
| `assets/social/preview.png` | 1280 × 640 | Repository social preview |
| `assets/banner/hero.gif` | 640 × 224 | Raster export for places that reject SVG |

The canvas stays wide and cinematic. Specimen plates are intentionally short: they behave like file headers, with the prose description below them in the README. This keeps the page from becoming a wall of cards.

## Motion

- Hand-built assets use SMIL (`<animate>`, `<animateMotion>`) because it survives GitHub's SVG handling without scripts.
- Loops run between 3 and 13 seconds. Nothing strobes. Opacity changes stay subtle and geometry morphs are restricted to a few tendrils so the SVG stays lean.
- The hero sigil breathes rather than spins. The neural field drifts. The telemetry bars settle once. The snake is the only continuous, obvious loop.
- The Action-generated snake uses CSS keyframes inside its own SVG. That is the upstream Platane format and a known working GitHub pattern; it is the one deliberate exception to the SMIL rule.
- GitHub renders README images inside an `<img>` context. They cannot read `prefers-reduced-motion` or respond to the visitor. The static sigil exists for contexts where motion is inappropriate.

## Accessibility

- Every content image has descriptive alt text. The divider is decorative and uses `alt=""`.
- The constellation has a `<details>` text equivalent listing all 19 instruments.
- Colour is never the only carrier of project status: plates repeat status in words, and telemetry prints numbers next to bars.
- The contribution calendar is decorative context; the raw snapshot in `data/telemetry.json` carries the actual dates and counts.
- The README avoids wide layout tables. The evidence table is short-string, three-column content that degrades acceptably on a phone.
- Alt text avoids promising content that is not in the image.

## Performance

- All SVG assets are hand-built vectors with no embedded rasters or base64 payloads.
- The README references roughly 500 KB of SVG, including the 159 KB hero. The remaining weight is mostly the animated hero and signature.
- Gradients and filters are shared through `<defs>`; repeated stars and grid lines are plain geometry.
- The hero GIF is a raster convenience export, not a README dependency. It stays under 2 MB.
- Images are served through GitHub's proxy. A refreshed asset can remain cached after the file changes; this is a GitHub behaviour, not a build bug.

## Content rules

- Projects appear only when a public repository or live URL has been verified.
- `SIH_Research_Material` stays off the profile because it contains personal face data.
- GlucoGuard carries an explicit "not a medical device" disclaimer wherever it is described.
- Follower counts, star counts and streak length are not used as status signals.
- The public telemetry card counts public data only. It is a record, not a scoreboard.

## File map

```text
assets/                 generated visual system
data/telemetry.json     checked-in public snapshot
scripts/build/          palette, type engine, SVG generators
scripts/telemetry.py    public data refresh + card render
scripts/render_media.py social PNG and hero GIF
scripts/validate_profile.py  structural and content validation
.github/workflows/      crawler, telemetry and validation jobs
docs/                   this system, deployment and credits
```
