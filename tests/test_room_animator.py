from pixel_studio.room.room_animator import render_room_frames

def test_animator_frame_count(palette, snapshot):
    frames = render_room_frames(palette, "SYMBIOTEX01", snapshot.recent_commits, snapshot.languages, frame_count=4, scale=1)
    assert len(frames) == 4
    assert all(f.size == (320, 136) for f in frames)
