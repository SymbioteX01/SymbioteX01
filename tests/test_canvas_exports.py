from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.gif_export import save_gif
from pixel_studio.canvas.hash import image_sha256
from pixel_studio.canvas.png_export import save_png
from pixel_studio.canvas.svg_export import buffer_to_svg_rects

def test_png_gif_svg_exports(tmp_path):
    b1 = PixelBuffer(8, 8, (10, 20, 30, 255))
    b2 = PixelBuffer(8, 8, (20, 30, 40, 255))
    i1, i2 = b1.to_image(), b2.to_image()
    png = save_png(i1, tmp_path / "a.png")
    gif = save_gif([i1, i2], tmp_path / "a.gif", duration_ms=100, colors=16)
    assert png.exists() and png.stat().st_size > 0
    assert gif.exists() and gif.stat().st_size > 0
    assert len(image_sha256(i1)) == 64
    assert buffer_to_svg_rects(b1)
