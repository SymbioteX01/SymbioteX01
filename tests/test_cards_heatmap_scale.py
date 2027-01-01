from pixel_studio.cards.heatmap_scale import contribution_level, level_color

def test_heatmap_levels(palette):
    assert contribution_level(0) == 0
    assert contribution_level(2) == 1
    assert contribution_level(5) == 2
    assert contribution_level(10) == 3
    assert contribution_level(30) == 4
    assert level_color(4, palette).startswith("#")
