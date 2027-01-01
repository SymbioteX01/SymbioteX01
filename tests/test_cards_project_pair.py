import xml.etree.ElementTree as ET
from pixel_studio.cards.project_card import render_project_card
from pixel_studio.config import load_projects_meta

def test_project_card_valid_svg(palette, snapshot):
    meta = load_projects_meta()
    svg = render_project_card(snapshot.repositories[0], meta["SIGNALKAVACH"], palette)
    ET.fromstring(svg)
    assert "SIGNALKAVACH" in svg
    assert "Python" in svg
