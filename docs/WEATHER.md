# Window Weather Modes

Weather is fetched from the public, keyless [Open-Meteo](https://open-meteo.com/) API for the configured coordinates in `data/config.json` (currently Pune, India, `Asia/Kolkata`).

| WMO Code | Daytime | Nighttime |
|---|---|---|
| `0`, `1` | `clear_day` (sky blue, sun, cloud) | `clear_night` (deep navy, stars, crescent moon) |
| `2`, `3` | `cloudy` | `cloudy` |
| `45`, `48` | `fog` | `fog` |
| `51–67`, `80–82` | `rain` | `rain` |
| `71–77`, `85–86` | `snow` | `snow` |
| `95–99` | `storm` | `storm` |

Preview stills for the four signature scenes are saved under `assets/room/weather-*.png`.
