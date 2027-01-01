from pixel_studio.fonts.registry import GLYPH_MAP

def test_all_digits_present():
    for d in "0123456789":
        assert d in GLYPH_MAP
        assert len(GLYPH_MAP[d]) == 7
        assert all(len(row) == 5 for row in GLYPH_MAP[d])
