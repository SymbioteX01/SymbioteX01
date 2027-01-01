from pixel_studio.config import load_room_layout

def test_layout_dimensions():
    layout = load_room_layout()
    assert layout["width"] == 320
    assert layout["height"] == 136
    assert 100 <= layout["floor_y"] < 136
