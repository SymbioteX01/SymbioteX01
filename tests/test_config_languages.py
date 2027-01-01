from pixel_studio.config import load_languages

def test_languages_have_book_colors():
    langs = load_languages()
    for name in ("Python", "TypeScript", "JavaScript", "HTML", "CSS", "Default"):
        assert name in langs
        assert langs[name]["book_color"].startswith("#")
