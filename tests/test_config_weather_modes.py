from pixel_studio.config import load_weather_modes

def test_weather_modes_keys():
    modes = load_weather_modes()
    for key in ("clear_night", "clear_day", "cloudy", "rain", "snow", "fog", "storm"):
        assert key in modes
