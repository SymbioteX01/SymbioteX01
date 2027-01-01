from pixel_studio.utils import wrap_text

def test_wrap_three_lines():
    text = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda"
    lines = wrap_text(text, max_chars=18, max_lines=3)
    assert 1 <= len(lines) <= 3
    assert all(len(ln) <= 18 for ln in lines)
