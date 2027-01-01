import xml.etree.ElementTree as ET
from pixel_studio.cards.projects_header import render_projects_header

def test_projects_header_valid_svg(palette):
    svg = render_projects_header(palette)
    ET.fromstring(svg)
    assert "stroke-dasharray" in svg
