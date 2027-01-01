import xml.etree.ElementTree as ET
from pixel_studio.cards.metrics_card import render_metrics_card

def test_metrics_card_valid_svg(palette, snapshot):
    svg = render_metrics_card(snapshot, palette)
    ET.fromstring(svg)
    assert "120 commits" in svg
