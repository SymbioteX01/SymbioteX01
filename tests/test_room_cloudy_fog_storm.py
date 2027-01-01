from pixel_studio.room.room_composer import render_room_frame

def test_extra_weather_modes_render(palette, snapshot):
    for mode in ("cloudy", "fog", "storm"):
        img = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode=mode, frame=14, scale=1)
        assert img.size == (320, 136)
