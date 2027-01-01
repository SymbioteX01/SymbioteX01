from pixel_studio.canvas.color import blend_pixel, darken, lerp_color

def test_blend_and_lerp():
    assert blend_pixel((0, 0, 0, 255), (255, 0, 0, 255)) == (255, 0, 0, 255)
    mid = lerp_color((0, 0, 0, 255), (100, 200, 50, 255), 0.5)
    assert mid == (50, 100, 25, 255)
    assert darken((100, 100, 100, 255), 0.5)[0] == 50
