from pixel_studio.utils import format_compact, format_with_commas

def test_format_compact_small():
    assert format_compact(793) == "793"

def test_format_compact_thousands():
    assert format_compact(3300) == "3.3K"
    assert format_compact(2000) == "2K"

def test_format_with_commas():
    assert format_with_commas(1146) == "1,146"
