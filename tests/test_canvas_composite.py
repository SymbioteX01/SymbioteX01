from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.composite import blit

def test_blit_respects_alpha():
    dst = PixelBuffer(10, 10, (1, 2, 3, 255))
    src = PixelBuffer(4, 4, (0, 0, 0, 0))
    src.set_pixel(1, 1, (200, 100, 50, 255))
    blit(dst, src, 2, 2)
    assert dst.get_pixel(2, 2) == (1, 2, 3, 255)
    assert dst.get_pixel(3, 3) == (200, 100, 50, 255)
