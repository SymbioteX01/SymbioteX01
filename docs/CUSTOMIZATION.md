# Customization

Edit `data/config.json` to adjust:
- `nameplate_text`: label on the cream sign above the monitor (`SYMBIOTEX01`).
- `display_name`, `bio_line_1`, `bio_line_2`, `category`: copy inside the `> ABOUT` card.
- `location`: city label, coordinates, timezone, and `weather_enabled` toggle.
- `links`: compact links rendered under the room image.
- `featured_repos`: the two public repository names displayed side by side under `> PROJECTS`.
- `room`: scale factor, animation frame count, frame duration, and terminal commit count.

Then rebuild locally:
```bash
python scripts/build_all.py
python scripts/validate_assets.py
pytest
```
