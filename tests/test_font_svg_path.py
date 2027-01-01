from pixel_studio.fonts.svg_text import pixel_text_svg_path

def test_svg_path_generation():
    el = pixel_text_svg_path("> ABOUT", x=10, y=10, fill="#55CC79", scale=2.0)
    assert el.startswith('<path d="M')
    assert 'fill="#55CC79"' in el
    assert 'shape-rendering="crispEdges"' in el
