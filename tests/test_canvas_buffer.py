from pixel_studio.canvas.buffer import PixelBuffer

def test_buffer_clip_and_bounds():
    buf = PixelBuffer(10, 10, (0, 0, 0, 255))
    buf.set_clip(2, 2, 4, 4)
    buf.fill_rect(0, 0, 10, 10, (255, 0, 0, 255))
    assert buf.get_pixel(1, 1) == (0, 0, 0, 255)
    assert buf.get_pixel(3, 3) == (255, 0, 0, 255)
