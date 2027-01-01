from pixel_studio.utils import clamp

def test_clamp_bounds():
    assert clamp(-5, 0, 10) == 0
    assert clamp(15, 0, 10) == 10
    assert clamp(4, 0, 10) == 4
