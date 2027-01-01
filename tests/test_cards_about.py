import xml.etree.ElementTree as ET
from pixel_studio.cards.about_card import render_about_card
from pixel_studio.config import load_profile_config

def test_about_card_valid_svg(palette, snapshot):
    svg = render_about_card(snapshot, load_profile_config(), palette, avatar_path=None)
    ET.fromstring(svg)
    assert "Ayush Amol Navale" in svg
