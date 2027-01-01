from pixel_studio.room.room_composer import render_room_frame

def test_rain_frames_animate(palette, snapshot):
    f0 = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode="rain", frame=0, scale=1)
    f4 = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode="rain", frame=4, scale=1)
    assert f0.tobytes() != f4.tobytes()
