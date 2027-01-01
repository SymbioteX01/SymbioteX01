from pixel_studio.config import load_profile_config

def test_profile_username():
    cfg = load_profile_config()
    assert cfg["username"] == "SymbioteX01"
    assert len(cfg["links"]) == 3
