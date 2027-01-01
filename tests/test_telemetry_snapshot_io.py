from pixel_studio.telemetry.snapshot_io import load_snapshot, save_snapshot
from pixel_studio.telemetry.validator import validate_snapshot

def test_snapshot_roundtrip(tmp_path, snapshot):
    p = tmp_path / "snap.json"
    save_snapshot(snapshot, p)
    loaded = load_snapshot(p)
    assert loaded.login == snapshot.login
    assert loaded.stats == snapshot.stats
    assert validate_snapshot(loaded) == []
