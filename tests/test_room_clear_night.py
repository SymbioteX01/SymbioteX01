from pixel_studio.room.room_composer import render_room_frame

def test_clear_night_renders(palette, snapshot):
    img = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode="clear_night", scale=1)
    assert img.size == (320, 136)
