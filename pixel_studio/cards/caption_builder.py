"""Build the concise one-line caption and 3 profile links under the room."""
from __future__ import annotations


def build_caption_html(profile_cfg: dict) -> str:
    city = profile_cfg.get("location", {}).get("label", "").strip()
    weather_enabled = bool(profile_cfg.get("location", {}).get("weather_enabled", False))
    if city and weather_enabled:
        lead = (
            f"The window shows the weather in {city} right now. "
            "The monitor scrolls my latest commits; the shelf holds a book for each language I write."
        )
    else:
        lead = (
            "The monitor scrolls my latest commits; "
            "the shelf holds a book for each language I write."
        )
    links = profile_cfg.get("links", [])
    link_html = " · ".join(f'<a href="{item["url"]}">{item["label"]}</a>' for item in links)
    return f"<p><sub>{lead}<br>{link_html}</sub></p>"
