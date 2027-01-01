from PIL import Image
from pixel_studio.avatar.contrast import enhance_contrast
from pixel_studio.avatar.crop import square_crop
from pixel_studio.avatar.grayscale import to_grayscale
from pixel_studio.avatar.quantize import pixelize_gray
from pixel_studio.avatar.svg_grid import build_avatar_svg_group

def test_avatar_transforms_and_fallback():
    img = Image.new("RGB", (60, 40), (120, 120, 120))
    sq = square_crop(img)
    assert sq.size == (40, 40)
    px = pixelize_gray(enhance_contrast(to_grayscale(sq)), grid_size=16)
    assert px.size == (16, 16)
    svg = build_avatar_svg_group(None, x=10, y=10, size=64, grid_size=16)
    assert 'stroke="#FFFFFF"' in svg
