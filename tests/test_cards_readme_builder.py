from pixel_studio.cards.readme_builder import build_readme_markdown
from pixel_studio.config import load_profile_config

def test_readme_has_reduced_motion_and_no_scripts(snapshot):
    cfg = load_profile_config()
    md = build_readme_markdown(cfg, snapshot.repositories[0], snapshot.repositories[1], "Pune")
    assert "prefers-reduced-motion: reduce" in md
    assert "assets/room/pixel-room.gif" in md
    assert "assets/room/pixel-room-still.png" in md
    assert "<script" not in md.lower()
