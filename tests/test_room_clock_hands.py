from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.room.clock_hands import draw_clock_hands

def test_clock_hands_change_with_time(palette):
    a = PixelBuffer(320, 136, (255, 255, 255, 255))
    b = PixelBuffer(320, 136, (255, 255, 255, 255))
    draw_clock_hands(a, palette, hour=3, minute=0)
    draw_clock_hands(b, palette, hour=9, minute=30)
    assert a.to_image().tobytes() != b.to_image().tobytes()
