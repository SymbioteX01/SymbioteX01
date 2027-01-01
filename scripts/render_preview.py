"""Capture desktop and mobile screenshots of docs/preview.html using Playwright."""
from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    preview_url = (ROOT / "docs" / "preview.html").as_uri()
    out_dir = ROOT / "docs" / "screenshots"
    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 980, "height": 1150}, device_scale_factor=2)
        page.goto(preview_url, wait_until="load")
        page.wait_for_timeout(400)
        page.screenshot(path=str(out_dir / "desktop.png"), full_page=True)

        mobile = browser.new_page(viewport={"width": 390, "height": 900}, device_scale_factor=2)
        mobile.goto(preview_url, wait_until="load")
        mobile.wait_for_timeout(400)
        mobile.screenshot(path=str(out_dir / "mobile.png"), full_page=True)
        browser.close()
    print(f"Saved screenshots in {out_dir}")


if __name__ == "__main__":
    main()
