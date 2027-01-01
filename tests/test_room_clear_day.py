from pixel_studio.room.room_composer import render_room_frame

def test_clear_day_sky_differs_from_night(palette, snapshot):
    night = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode="clear_night", scale=1)
    day = render_room_frame(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, weather_mode="clear_day", scale=1)
    assert night.getpixel((30, 30)) != day.getpixel((30, 30))
