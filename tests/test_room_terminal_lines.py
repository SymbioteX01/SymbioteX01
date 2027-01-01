from pixel_studio.room.terminal_prompt import build_terminal_lines

def test_terminal_includes_prompt_and_commits(snapshot):
    lines = build_terminal_lines(snapshot.recent_commits, max_chars=30)
    assert lines[0] == ("prompt", "$ git log --oneline")
    assert all(len(text) <= 30 for _, text in lines)
