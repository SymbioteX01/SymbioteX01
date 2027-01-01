from pixel_studio.icons.svg_icon import render_icon_svg

def test_icon_svg_contains_rects():
    svg = render_icon_svg("signalkavach", 0, 0, 72)
    assert "<rect " in svg
    assert 'shape-rendering="crispEdges"' in svg
