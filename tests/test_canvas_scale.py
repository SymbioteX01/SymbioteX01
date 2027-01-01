from PIL import Image
from pixel_studio.canvas.scale import scale_nearest

def test_nearest_scale_exact_multiple():
    img = Image.new("RGB", (10, 5), (10, 20, 30))
    out = scale_nearest(img, 3)
    assert out.size == (30, 15)
