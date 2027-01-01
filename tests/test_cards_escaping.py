from pixel_studio.cards.escaping import esc

def test_xml_escaping():
    assert "&lt;script&gt;" in esc("<script>")
    assert "&amp;" in esc("A & B")
    assert "&quot;" in esc('"x"')
