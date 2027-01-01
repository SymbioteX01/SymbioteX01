from pixel_studio.room.weather.resolver import resolve_weather_mode

def test_resolver_mappings():
    assert resolve_weather_mode(0, False) == "clear_night"
    assert resolve_weather_mode(0, True) == "clear_day"
    assert resolve_weather_mode(3, True) == "cloudy"
    assert resolve_weather_mode(45, False) == "fog"
    assert resolve_weather_mode(61, True) == "rain"
    assert resolve_weather_mode(73, False) == "snow"
    assert resolve_weather_mode(95, True) == "storm"
