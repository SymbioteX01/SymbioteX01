import xml.etree.ElementTree as ET
from pixel_studio.cards.activity_card import render_activity_card

def test_activity_card_valid_svg(palette, snapshot):
    svg = render_activity_card(snapshot, palette)
    ET.fromstring(svg)
    assert "CURRENT STREAK" in svg
    assert "BEST STREAK" in svg
    assert "THIS YEAR" in svg
