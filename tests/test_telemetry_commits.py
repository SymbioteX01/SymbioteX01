from pixel_studio.telemetry.commit_picker import pick_recent_commits
from pixel_studio.telemetry.commit_sanitizer import sanitize_commit_subject

def test_sanitize_and_exclude_profile_repo():
    assert sanitize_commit_subject("feat:\tline\nwrap") == "feat: line wrap"
    nodes = [
        {"name": "SymbioteX01", "defaultBranchRef": {"target": {"history": {"nodes": [{"messageHeadline": "skip", "committedDate": "2027-01-01T00:00:00Z"}]}}}},
        {"name": "Apex", "defaultBranchRef": {"target": {"history": {"nodes": [{"messageHeadline": "feat: bench", "committedDate": "2026-12-31T00:00:00Z"}]}}}},
    ]
    picked = pick_recent_commits(nodes, exclude_repo="SymbioteX01")
    assert len(picked) == 1
    assert picked[0].repo == "Apex"
