from pixel_studio.config import DATA_DIR
from pixel_studio.telemetry.snapshot_io import load_snapshot
from pixel_studio.telemetry.validator import validate_snapshot

def test_checked_in_telemetry_is_valid():
    snap = load_snapshot(DATA_DIR / "telemetry.json")
    assert validate_snapshot(snap) == []
    assert snap.login == "SymbioteX01"
    assert snap.stats.stars >= 0
