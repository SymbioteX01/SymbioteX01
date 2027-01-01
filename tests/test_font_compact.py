from pixel_studio.fonts.compact_digits import TINY_GLYPHS, measure_tiny

def test_tiny_font_dimensions():
    for ch, rows in TINY_GLYPHS.items():
        assert len(rows) == 5
        assert all(len(r) == 3 for r in rows)
    assert measure_tiny("AB", scale=1)[0] == 7
