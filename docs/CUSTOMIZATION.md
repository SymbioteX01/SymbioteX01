# Customisation

The visual system is generated, not hand-edited. Change the source, rerender, then validate.

## Quick start

```bash
python -m pip install -r scripts/requirements-dev.txt
python -m scripts.build.render_brand
python -m scripts.build.render_sections
python scripts/telemetry.py --offline
python scripts/preview_assets.py
python scripts/validate_profile.py
```

`render_brand` rebuilds the hero, sigil, divider and signature. `render_sections` rebuilds the field note, constellation, specimen plates, telemetry card and local crawler fallbacks. `telemetry.py --offline` re-renders the card from the checked-in snapshot without touching the network.

Preview PNGs land in `tmp/previews/` for a fast visual check. Open them at full size; the SVG labels are small by design.

## Change the palette

Edit the tokens in `scripts/build/palette.py`:

```python
BLACK = "#000000"
DEEP = "#8B0000"
RED = "#E50914"
SILVER = "#C0C0C0"
WHITE = "#F7F8FA"
```

Then rebuild every generated asset. The raster exports need a second pass:

```bash
python -m scripts.build.render_brand
python -m scripts.build.render_sections
python scripts/telemetry.py --offline
python scripts/render_media.py --gif
```

The snake colours live in two places: the `color_snake` / `color_dots` query strings in `.github/workflows/snake.yml`, and `_snake_palette()` in `scripts/build/render_sections.py` for the fallback. Keep them aligned.

## Change the words

| Copy | Source |
|---|---|
| Hero eyebrow, wordmark, subtitle, footer labels | `scripts/build/render_brand.py` → `build_hero()` |
| Field-note headline and labels | `scripts/build/render_sections.py` → `build_neural_field()` |
| Constellation title, disciplines, tool names | `scripts/build/render_sections.py` → `build_constellation()` |
| Project plates | `PROJECTS` in `scripts/build/render_sections.py` |
| Telemetry headings and annotations | `build_telemetry()` / `render_telemetry()` |
| Crawler labels | `build_snake()` |
| Signature | `build_signature()` |
| README prose and evidence | `README.md` |

The display fonts are converted to outlines, so the text is not searchable inside the generated SVG. Keep the source strings as the canonical copy.

## Replace a display font

1. Add the `.ttf` and its OFL licence under `scripts/fonts/`.
2. Update the path or axes in `scripts/build/typography.py`.
3. Adjust the size and tracking at the call site; outlines do not reflow automatically.
4. Rerender and inspect the preview at full size.
5. Add the new font and licence to `docs/ASSET-CREDITS.md`.

Do not leave a font reference as a runtime `<link>` or `@import`. The profile must render without network font requests.

Small labels use the `MONO` system stack. Changing that stack changes every label at once; test on Windows, macOS and Linux if you care about exact spacing.

## Update the verified content

### Telemetry

`scripts/telemetry.py` defaults to `SymbioteX01`. To use another account, change `USER` and run:

```bash
python scripts/telemetry.py
```

The script reads the public profile, public repositories, language byte totals and the contribution calendar. It keeps the last complete language totals if GitHub rate-limits the unauthenticated language endpoint. In Actions the job token avoids that limit.

Run `python scripts/telemetry.py --no-render` to refresh only `data/telemetry.json`. Run `--offline` to rebuild the SVG from the checked-in snapshot without a network call.

### Projects

Edit `PROJECTS` in `scripts/build/render_sections.py`:

```python
{
    "slug": "name",          # assets/projects/name.svg
    "index": "04",
    "title": "NAME",
    "kind": "CATEGORY / FORM",
    "status": "PUBLIC REPO / ...",
    "stack": "TOOL · TOOL · TOOL",
    "note": "ONE SHORT LINE.",
    "glyph": "orbit",        # orbit, pulse or glucose
}
```

Then add the matching README block and link. Rules:

- Link only a public repository or a live URL you have opened yourself.
- Do not add a project while its repository is private or unconfirmed.
- Keep personal data out of specimen plates. `SIH_Research_Material` is deliberately excluded because it contains face data.
- Put medical disclaimers directly beside any health project.
- Delete the old plate if the project is removed.

### Evidence

The evidence table is plain Markdown. Add only records with a certificate, transcript, public post or other checkable source. Do not add expected graduation dates, invented metrics or participation claims you cannot support.

### Contact

Update the links in the **Connection** section of `README.md`. The current verified destinations are GitHub, Ayushverse and the public email. Add LinkedIn only after the exact profile URL has been opened and confirmed.

## Regenerate the social preview

```bash
python scripts/render_media.py          # assets/social/preview.png
python scripts/render_media.py --gif    # assets/banner/hero.gif
```

The social preview is a separate upload in repository settings. It is not controlled by README Markdown.

## Change the crawler

The daily job writes both theme variants through [Platane/snk](https://github.com/Platane/snk):

```yaml
outputs: |
  assets/animations/snake-dark.svg?palette=github-dark&color_snake=%23E50914
  assets/animations/snake-light.svg?palette=github-light&color_snake=%238B0000
```

To change the dot ramp, add a five-colour `color_dots` list. To change the schedule, edit the cron expression. To rebuild the local fallback instead of waiting for Actions:

```bash
python -m scripts.build.render_sections
```

The fallback is honestly labelled as a snapshot. The Action overwrites it on the next successful run.

## Before every commit

```bash
python scripts/validate_profile.py
```

The validator checks:

- every local README asset exists and stays within the size budget;
- no external badge or stat-card URLs remain;
- SVGs contain no scripts, event handlers or external references;
- internal anchors and external destinations are allowed;
- telemetry counts agree with the calendar;
- workflows are valid YAML with the expected permissions and triggers;
- obsolete files and unverified project names are not referenced.
