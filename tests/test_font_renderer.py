from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.fonts.renderer import draw_text_centered

def test_draw_text_centered_sets_pixels():
    buf = PixelBuffer(80, 20, (0, 0, 0, 255))
    draw_text_centered(buf, "HI", 40, 6, (255, 255, 255, 255))
    img = buf.to_image()
    assert any(p[:3] == (255, 255, 255) for p in img.get_flattened_data())
