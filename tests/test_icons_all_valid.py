from pixel_studio.icons.badge import ICON_MAP
from pixel_studio.icons.grid import validate_icon_grid

def test_every_icon_is_16x16():
    assert len(ICON_MAP) >= 14
    for name, grid in ICON_MAP.items():
        validate_icon_grid(grid)
