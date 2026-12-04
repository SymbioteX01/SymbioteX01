# Organic Motion Engine

The SYMBIOTEX organic motion system is a deterministic, build-time SVG compiler.
It turns seeded tendril geometry, fixed-topology path states and a small neural
graph into three looping scenes, then compiles each scene twice: an animated SVG
with SMIL and a true static SVG with zero animation elements. GIFs are exported
from the same SMIL timeline for places that cannot display SVG.

Nothing in `assets/motion/` loads JavaScript, web fonts, external CSS or remote
images. GitHub can serve the SVGs inside an `<img>` tag exactly as they are.

## Scenes

| Scene | Canvas | Loop | FPS | Animated SVG | Still SVG | GIF |
|---|---:|---:|---:|---:|---:|---:|
| `banner-organic` | 1600×560 | 6.4 s | 12.5 | 107.5 KB | 91.0 KB | 114 KB |
| `tendril-growth` | 1000×600 | 7.2 s | 12.5 | 104.1 KB | 42.8 KB | 348 KB |
| `neural-network` | 1200×620 | 7.2 s | 12.5 | 48.1 KB | 40.0 KB | 173 KB |
| `symbiotex-sigil-still` | 900×900 | static | — | — | 62.0 KB | — |

All three GIFs are 800 px wide, 80 ms per frame and loop forever. The six scene
SVGs total 433.5 KB; the GIFs total 635.7 KB. The README embeds the flagship
banner (animated SVG plus reduced-motion still) and both study GIFs (each with a
reduced-motion still), for a referenced payload of 1241 KB against the 1400 KB
budget.

- `banner-organic`: the flagship. A crimson eye, three hand-authored tendon
  bands, recursive tendrils and a chrome wordmark.
- `tendril-growth`: a full-frame organism that grows, holds and retracts through
  a seven-key fixed-topology morph. The still uses the exact freeze keyframe.
- `neural-network`: a seeded 46-node / 68-edge graph with 14 travelling pulses,
  deterministic node placement and a protected title keep-out.

## Architecture

```
scripts/animation/
  config.py       bounds, keep-outs, taper and tendril configuration
  rng.py          named deterministic random streams
  tendril.py      recursive branch geometry and growth statistics
  timeline.py     easing, growth envelopes and keyframe sampling
  morph.py        absolute-path parser, compatibility check, SMIL morph compiler
  states.py       fixed-topology ribbons, veins, resampling and sway
  neural.py       seeded graph, edge curves, pulse sampling
  sigil.py        true-static 900×900 sigil compiler
  scenes/
    common.py     shared gradients, filters, eye, HUD, drift motes
    banner.py     flagship composition
    tendril_growth.py
    neural_network.py
  build.py        writes six SVGs, the sigil and manifest.json
  export.py       drives SMIL in headless Chromium and writes the GIFs
  validate_assets.py
  perf.py
```

The scene functions are pure: a scene is a function of its `SceneSpec`, seed and
normalized phase. No asset reads the wall clock. Random choices come from
`scripts.animation.rng.stream()`, which hashes a named seed and label.

### Fixed-topology morphing

SMIL can only interpolate a `d` attribute when every keyframe has the same
command sequence. `states.fixed_state()` resamples every branch to a fixed point
count and collapses the unused tail onto the growth tip. The ribbon and vein
therefore keep an identical `M/C/Z` fingerprint at every keyframe. `morph.py`
parses absolute paths, rejects relative commands and arcs, and verifies command
arity before emitting an animation. If a topology is incompatible, the scene
falls back to the freeze pose rather than emitting a broken animation.

Minor twigs do not morph. They are emitted at the freeze pose and faded as
groups; this keeps the banner near 108 KB instead of doubling its size for
motion that would be invisible at README scale.

## Build

```bash
python scripts/animation/build.py            # write all assets and manifest
python scripts/animation/build.py --check    # fail if any asset is out of date
python scripts/animation/build.py --scene banner-organic
```

The build writes:

```
assets/motion/banner-organic.svg
assets/motion/banner-organic-still.svg
assets/motion/tendril-growth.svg
assets/motion/tendril-growth-still.svg
assets/motion/neural-network.svg
assets/motion/neural-network-still.svg
assets/motion/manifest.json
assets/logo/symbiotex-sigil-still.svg
```

`manifest.json` records dimensions, duration, frame count, seed, per-file byte
counts, SHA-256 hashes, path/use/ID counts, SMIL counts and GIF metadata. The
`--check` mode rebuilds every SVG in memory and compares bytes; it is the
cross-platform determinism gate.

The new sigil is written to `assets/logo/symbiotex-sigil-still.svg`. The Phase 1
`assets/logo/symbiotex-sigil-static.svg` is deliberately left untouched even
though its historical name says “static”; it contains SMIL and is still used by
the Phase 1 pages.

## Local preview

Serve the repository root so the relative asset paths resolve:

```bash
python -m http.server 8000
```

Then open any scene directly:

- `http://localhost:8000/assets/motion/banner-organic.svg`
- `http://localhost:8000/assets/motion/tendril-growth.svg`
- `http://localhost:8000/assets/motion/neural-network.svg`
- `http://localhost:8000/assets/motion/neural-network.gif`

For the Phase 2B tendril specimen preview, run
`python -m scripts.animation.preview`; it writes an SVG and PNG under
`tmp/phase2b/`. To exercise the README’s `<picture>` selection, use a Markdown
preview that permits inline HTML or view the README on GitHub.

## GIF export

```bash
python scripts/animation/export.py
python scripts/animation/export.py --scene neural-network
python scripts/animation/export.py --colors 96
```

The exporter loads the animated SVG inline in headless Chromium, sets
`setCurrentTime(N / fps)` for every frame, screenshots at the target GIF size and
quantizes every frame against one shared palette. The GIF is written with a
single global colour table, 80 ms frames, infinite loop and `disposal=1`, which
stores only changed pixels while remaining pixel-identical on playback.

Frame N is always `N / fps`, so the export does not depend on browser timing.
The GIFs are checked-in artefacts: regenerate them when a scene’s visual output
changes, then rebuild `manifest.json` so its hashes stay correct. Cross-platform
raster output can differ by a few least-significant bits; the SVG build is the
byte-deterministic contract.

## Reduced motion

The README uses a `<picture>` element:

```html
<picture>
  <source media="(prefers-reduced-motion: reduce)"
          srcset="assets/motion/banner-organic-still.svg">
  <img src="assets/motion/banner-organic.svg" ...>
</picture>
```

The still is a true static SVG: zero `<animate>`, `<animateTransform>`,
`<animateMotion>` or `<set>` elements. It is compiled from the same geometry at
the same freeze phase, so it is a pose of the animation rather than a different
drawing.

GitHub’s README renderer supports `<picture>` for colour schemes; support for
`prefers-reduced-motion` in that context is a platform detail and can change.
Readers who need a guaranteed static image can open the still directly; all
three scenes are embedded, and each has a static SVG fallback.

## Validation and tests

```bash
python scripts/animation/validate_assets.py
python scripts/animation/perf.py
python -m unittest discover -s tests -v
python scripts/validate_profile.py
```

`validate_assets.py` parses all seven SVGs, checks dimensions and metadata,
rejects scripts/external references/embedded rasters, verifies unique IDs and
resolved `url(#…)` references, validates every path grammar, asserts stills have
zero SMIL, inspects GIF colour tables/timing/loop metadata, recomputes manifest
hashes and (by default) builds every scene twice to prove determinism. It also
checks the README contract and the Phase 1 asset preservation rules.

The unit suite covers path parsing and incompatibility, easing and growth
envelopes, fixed-topology states, neural graph invariants, scene compilation,
asset/GIF metadata, build determinism, reduced-motion markup, performance
budgets and visual regression.

## Visual regression

Visual baselines live in `tests/animation/baselines/`. They are generated on
Linux with the Playwright Chromium build used by CI, because font rasterization
and subpixel antialiasing differ between operating systems. The motion workflow
renders each still and each animated scene at its freeze time, compares the
result to the baseline with a small per-pixel tolerance and uploads a diff
artifact on failure.

To refresh baselines intentionally:

```bash
python tests/animation/test_visual.py --update-baselines
```

Only regenerate baselines on Linux. A Windows-generated baseline is useful for
local inspection but is not the CI reference.

## Performance

Measured on the development machine with `python scripts/animation/perf.py`
(medians of three in-memory builds; timings are indicative, not a promise):

| Stage | Median |
|---|---:|
| Banner animated + still | 539 ms |
| Tendril growth animated + still | 350 ms |
| Neural network animated + still | 163 ms |
| Full manifest build | 3.56 s |

The SVG payload is dominated by path data. Gzip transfer sizes are much smaller:
25.0 KB for the animated banner, 19.5 KB for tendril growth and 6.6 KB for the
neural field. The README loads one of the two banner variants (browser-dependent
media selection), not both in normal rendering; the 1241 KB referenced payload
counts both conservatively.

## Phase 1 compatibility

- The Phase 1 palette, Archivo wordmark, silver rim light, crimson accent and
  monospace HUD copy are reused rather than replaced.
- Existing assets under `assets/banner/`, `assets/animations/`,
  `assets/graphics/`, `assets/projects/` and `assets/logo/` are untouched.
- `assets/logo/symbiotex-sigil-static.svg` remains byte-for-byte unchanged.
- The README keeps its Phase 1 images and links; the new section adds one
  flagship embed and two study GIFs with still fallbacks.
- `scripts/validate_profile.py` continues to validate the old profile and now
  also checks the motion assets, dimensions, docs and workflow.

## Limitations

- SMIL is supported by modern browsers but is deprecated in some engine roadmaps;
  the static and GIF variants exist so the work survives that risk.
- GitHub may cache README images and may not honour every media feature inside
  `<picture>`; the still is always available as a direct link.
- GIF export is raster and platform-dependent at the least-significant-bit level.
  It is not part of the byte-for-byte `build.py --check` contract.
- The engine favours a small, fixed set of hand-authored compositions over a
  general-purpose animation runtime. Adding a scene means adding a module and a
  `SceneSpec`, not feeding arbitrary SVG through a morph compiler.
- The neural graph is decorative, not a simulation or a model of a real network.

## Adding a scene

1. Add a module under `scripts/animation/scenes/` with a `SceneSpec` and
   `build_animated()` / `build_still()` functions.
2. Register it in `scenes/__init__.py`.
3. Run `python scripts/animation/build.py`, then export its GIF.
4. Add it to `validate_assets.py` only if it needs a bespoke invariant; the
   registry already covers the standard checks.
5. Embed it in the README with a still fallback if it belongs in the motion
   showcase.
