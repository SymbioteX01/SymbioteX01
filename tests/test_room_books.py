from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.room.bookshelf_layout import draw_language_books

def test_books_match_languages(snapshot):
    buf = PixelBuffer(320, 136, (0, 0, 0, 255))
    drawn = draw_language_books(buf, snapshot.languages)
    assert drawn == ["Python", "TypeScript", "JavaScript"]
