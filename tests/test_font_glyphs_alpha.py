from pixel_studio.fonts.registry import GLYPH_MAP

def test_all_uppercase_letters_present():
    for code in range(ord("A"), ord("Z") + 1):
        ch = chr(code)
        assert ch in GLYPH_MAP
        assert len(GLYPH_MAP[ch]) == 7
        assert all(len(row) == 5 for row in GLYPH_MAP[ch])
