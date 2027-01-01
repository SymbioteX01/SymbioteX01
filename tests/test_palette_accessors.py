def test_palette_room_and_dashboard(palette):
    assert len(palette.room_rgb("wall_base")) == 3
    assert len(palette.room_rgba("cat_body", 200)) == 4
    assert palette.weather_rgb("night_sky") == (9, 24, 57)
    assert palette.dash("accent_green").startswith("#")
