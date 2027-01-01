from pixel_studio.models import CalendarDay
from pixel_studio.telemetry.streak_calc import compute_streaks

def test_streak_calculation():
    days = [
        CalendarDay("2026-01-01", 1),
        CalendarDay("2026-01-02", 2),
        CalendarDay("2026-01-03", 3),
        CalendarDay("2026-01-04", 0),
        CalendarDay("2026-01-05", 1),
        CalendarDay("2026-01-06", 2),
        CalendarDay("2026-01-07", 0),
    ]
    cur, best = compute_streaks(days)
    assert cur == 2
    assert best == 3
