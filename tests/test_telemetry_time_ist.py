from pixel_studio.telemetry.time_ist import local_clock_hm

def test_parse_observed_time():
    assert local_clock_hm("2027-01-01T14:45") == (14, 45)
    h, m = local_clock_hm("")
    assert 0 <= h < 24 and 0 <= m < 60
