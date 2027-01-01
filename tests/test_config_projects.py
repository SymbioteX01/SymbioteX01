from pixel_studio.config import load_projects_meta

def test_featured_projects_defined():
    meta = load_projects_meta()
    assert "SIGNALKAVACH" in meta
    assert "medilens-ai-plus" in meta
