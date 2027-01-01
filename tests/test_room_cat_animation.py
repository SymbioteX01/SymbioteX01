from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.room.cat_tail import draw_cat_tail
from pixel_studio.room.cat_zzz import draw_cat_zzz

def test_cat_tail_and_zzz_animate(palette):
    a = PixelBuffer(320, 136, (0, 0, 0, 255))
    b = PixelBuffer(320, 136, (0, 0, 0, 255))
    draw_cat_tail(a, palette, frame=0)
    draw_cat_zzz(a, palette, frame=0)
    draw_cat_tail(b, palette, frame=10)
    draw_cat_zzz(b, palette, frame=10)
    assert a.to_image().tobytes() != b.to_image().tobytes()
