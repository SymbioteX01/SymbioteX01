from pixel_studio.room.room_composer import render_room_frame

def test_snow_frames_animate(palette, snapshot):
    f0 = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode="snow", frame=0, scale=1)
    f3 = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode="snow", frame=3, scale=1)
    assert f0.tobytes() != f3.tobytes()
