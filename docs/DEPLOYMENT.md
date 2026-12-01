# Deployment

How to publish this profile and keep its generated assets fresh.

## 1. The profile repository

GitHub shows a README on a profile only when it lives in a **public repository named exactly like the account**: `SymbioteX01`. The README must be at the repository root.

If the repository already exists, update it in place. If starting from scratch:

```bash
git init -b main
git add .
git commit -m "feat: launch SYMBIOTEX profile"
git remote add origin https://github.com/SymbioteX01/SymbioteX01.git
git push -u origin main
```

Do not rename the repository after publishing. The profile README depends on the exact name.

## 2. Enable the Actions

The crawler and telemetry jobs commit their own output, so the workflow token needs write access.

1. Open **Settings → Actions → General**.
2. Under **Workflow permissions**, select **Read and write permissions**.
3. Save.
4. Open the **Actions** tab and enable the workflows if GitHub asks for confirmation.

The repository contains three jobs:

| Workflow | Trigger | What it changes |
|---|---|---|
| `snake.yml` | Daily at 03:17 UTC + manual | `assets/animations/snake-dark.svg`, `snake-light.svg` |
| `telemetry.yml` | Daily at 03:37 UTC + manual | `data/telemetry.json`, `assets/graphics/telemetry.svg` |
| `validate.yml` | Push, pull request, manual | Nothing; fails on broken paths, unsafe SVG, invalid data or workflow mistakes |

Run the two refresh jobs once manually after the first push:

**Actions → Refresh contribution crawler → Run workflow**  
**Actions → Refresh public telemetry → Run workflow**

Commits pushed with the automatic `GITHUB_TOKEN` do not trigger other workflows. That is intentional: it prevents a refresh loop. Run validation locally before pushing, or trigger it manually after a refresh if you want a second check.

## 3. Repository social preview

GitHub does not read a social preview from the repository automatically. Upload it once:

**Settings → General → Social preview → Edit → Upload an image**

Use `assets/social/preview.png` (1280 × 640). If the hero changes, regenerate both the preview and the optional GIF:

```bash
python scripts/render_media.py
python scripts/render_media.py --gif
```

The GIF is only for social posts, slides and chat. The README deliberately uses the sharper, smaller SVG.

## 4. Local build

Requirements: Python 3.12+ and, for visual QA, Chrome or Edge, or a Playwright Chromium install. From the repository root:

```bash
python -m pip install -r scripts/requirements-dev.txt
python -m scripts.build.render_brand
python -m scripts.build.render_sections
python scripts/telemetry.py --offline
python scripts/preview_assets.py
python scripts/validate_profile.py
```

`scripts/requirements-dev.txt` includes Pillow and Playwright for local raster exports. The scheduled workflows install only `scripts/requirements.txt` (fontTools and PyYAML), so CI stays light.

Preview screenshots are written to `tmp/previews/`, which is git-ignored.

## 5. Verify the live profile

Open <https://github.com/SymbioteX01> in a private window.

- [ ] The hero, field note, constellation, three specimen plates, telemetry card, crawler and signature all render.
- [ ] The header links jump to the right sections.
- [ ] Both Ayushverse links open the live site; NetPulse and GlucoGuard open their repositories.
- [ ] The email link opens a compose window.
- [ ] The light and dark variants of the crawler both load when the OS theme changes.
- [ ] No external badge or stat card requests appear in the browser network panel.
- [ ] The evidence log matches the live certificate archive.

GitHub caches README images through its proxy. A file changed by a workflow may keep showing the previous version for a while. Confirm the new SVG is committed before assuming the render is broken.

## 6. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| A refresh job fails with `403` while pushing | Workflow token is read-only | Enable **Read and write permissions**, rerun |
| Workflow never runs on schedule | Workflow is not on the default branch, or Actions are disabled | Merge to `main`; enable Actions |
| Snake still shows the fallback | The crawler job has not completed, or GitHub is caching the old image | Run `snake.yml`, confirm both SVGs were committed, wait for cache |
| Telemetry card shows older counts | Scheduled refresh is delayed, or the API fell back to the checked-in snapshot | Run `telemetry.yml` manually; check the job log |
| Build fails with a missing font | `scripts/fonts/` was not committed | Restore the three `.ttf` files and the OFL licence texts |
| Validation reports a missing asset | A README image path was renamed or deleted | Re-render or update the README path |
| `python` is not found | Python is not on `PATH` | Install Python 3.12+ or use the `py` launcher |

## 7. Known limits

- **Scheduled runs are best effort.** GitHub can delay cron jobs during high load. Treat the timestamps inside the assets as the truth, not the cron expression.
- **Telemetry is public-only by design.** Private contributions are never requested or displayed.
- **The crawler follows the profile's contribution settings.** If private contribution counts are enabled on the GitHub profile, the upstream Action may include their anonymised totals. The custom telemetry card will not.
- **SVG motion cannot respect reduced-motion inside an `<img>`.** Use `assets/logo/symbiotex-sigil-static.svg` in contexts that require stillness.
- **GitHub sanitises README HTML.** No scripts, iframes, external CSS or event handlers are used.
- **Interface labels use a system monospace stack.** Exact letterforms vary slightly by platform; the display wordmarks are outlines and do not.
- **Image proxy caching can outlast a workflow run.** This is normal.
- **The profile is intentionally static HTML.** Counts and project details change only when a generator or the README is updated, never at page load.

## 8. Security notes

- No personal access token is stored in the repository.
- The workflows use the ephemeral `GITHUB_TOKEN` with the narrowest permission needed.
- Workflow actions are referenced by major version tags (`actions/checkout@v4`, `actions/setup-python@v5`, `Platane/snk/svg-only@v3`).
- The validator rejects scripts, external references and event handlers in the hand-built SVGs.
- No private or sensitive project data is featured.
