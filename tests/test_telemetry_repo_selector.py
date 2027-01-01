from pixel_studio.telemetry.repo_selector import select_featured_repos

def test_select_preferred_pair(snapshot):
    left, right = select_featured_repos(snapshot.repositories, ["medilens-ai-plus", "SIGNALKAVACH"])
    assert left.name == "medilens-ai-plus"
    assert right.name == "SIGNALKAVACH"
