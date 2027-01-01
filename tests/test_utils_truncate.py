from pixel_studio.utils import truncate_text

def test_truncate_short():
    assert truncate_text("hello", 10) == "hello"

def test_truncate_long():
    out = truncate_text("one two three four five", 12)
    assert len(out) <= 12
    assert out.endswith("...")
