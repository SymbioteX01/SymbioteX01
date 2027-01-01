"""Build the subdued footer attribution line."""
from __future__ import annotations


def build_footer_html(username: str) -> str:
    return (
        f'<p><sub>Pixel Studio · original build for {username} · '
        'inspired by <a href="https://www.gitskins.com/templates">GitSkins</a></sub></p>'
    )
