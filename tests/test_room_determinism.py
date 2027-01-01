from pixel_studio.canvas.hash import image_sha256
from pixel_studio.room.room_composer import render_room_frame

def test_room_render_is_deterministic(palette, snapshot):
    a = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode="clear_night", frame=5, hour=21, minute=30, scale=2)
    b = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode="clear_night", frame=5, hour=21, minute=30, scale=2)
    assert image_sha256(a) == image_sha256(b)
