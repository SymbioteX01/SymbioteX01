"""Strict XML/HTML escaping helpers preventing injection in generated SVGs."""
from __future__ import annotations

import html


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)
