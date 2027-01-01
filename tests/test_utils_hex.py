from pixel_studio.utils import hex_to_rgb, hex_to_rgba
import pytest

def test_hex_to_rgb_full():
    assert hex_to_rgb("#171C2E") == (0x17, 0x1C, 0x2E)

def test_hex_to_rgb_shorthand():
    assert hex_to_rgb("#FFF") == (255, 255, 255)

def test_hex_to_rgba_alpha():
    assert hex_to_rgba("#000000", 128) == (0, 0, 0, 128)

def test_hex_invalid():
    with pytest.raises(ValueError):
        hex_to_rgb("bad-color")
