from pixel_studio.fonts.engine import measure_text

def test_measure_empty_and_word():
    assert measure_text("", scale=2) == (0, 14)
    w, h = measure_text("ABC", scale=2, tracking=1)
    assert w == (3 * 5 + 2) * 2
    assert h == 14
