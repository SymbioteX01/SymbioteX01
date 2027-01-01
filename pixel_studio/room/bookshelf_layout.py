"""Arrange colored shelf books dynamically from SymbioteX01's real languages."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.config import load_languages
from pixel_studio.models import LanguageEntry
from pixel_studio.room.book_sprite import draw_book

BOOK_SPECS = (
    (9, 14),
    (7, 13),
    (8, 15),
    (5, 14),
    (4, 16),
)


def draw_language_books(
    buf: PixelBuffer,
    languages: list[LanguageEntry],
    shelf_x: int = 240,
    shelf_y: int = 56,
    max_books: int = 5,
) -> list[str]:
    lang_styles = load_languages()
    chosen = languages[:max_books]
    # Re-order visually slightly so bright yellow sits prominently if present,
    # while keeping every real top language represented on the shelf.
    cursor_x = shelf_x + 3
    drawn: list[str] = []
    for idx, entry in enumerate(chosen):
        bw, bh = BOOK_SPECS[idx % len(BOOK_SPECS)]
        style = lang_styles.get(entry.name, lang_styles["Default"])
        draw_book(buf, cursor_x, shelf_y, bw, bh, style["book_color"], style["book_hi"])
        cursor_x += bw + 1
        drawn.append(entry.name)
    return drawn
