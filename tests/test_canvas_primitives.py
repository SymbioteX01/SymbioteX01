from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.primitives import draw_line, draw_rect_outline, fill_circle, fill_trapezoid

def test_primitives_draw_pixels():
    buf = PixelBuffer(40, 40, (0, 0, 0, 255))
    draw_rect_outline(buf, 2, 2, 10, 10, (255, 0, 0, 255))
    draw_line(buf, 0, 0, 10, 10, (0, 255, 0, 255))
    fill_circle(buf, 25, 25, 5, (0, 0, 255, 255))
    fill_trapezoid(buf, 10, 15, 15, 6, 20, 25, (255, 255, 0, 255))
    assert buf.get_pixel(2, 3) == (255, 0, 0, 255)
    assert buf.get_pixel(2, 2) == (0, 255, 0, 255)
    assert buf.get_pixel(25, 25) == (0, 0, 255, 255)
