from pixel_studio.fonts.registry import get_glyph

def test_symbols_and_fallback():
    for ch in (" ", ">", ":", "-", "_", "/", ".", "#"):
        assert len(get_glyph(ch)) == 7
    assert get_glyph("☃") == get_glyph("?")
