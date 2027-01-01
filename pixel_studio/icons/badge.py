"""Registry mapping project icon identifiers to 16x16 pixel matrices."""
from pixel_studio.icons import signalkavach as _icon_signalkavach
from pixel_studio.icons import medilens as _icon_medilens
from pixel_studio.icons import cybersentinel as _icon_cybersentinel
from pixel_studio.icons import gardi_plan as _icon_gardi_plan
from pixel_studio.icons import paisakavach as _icon_paisakavach
from pixel_studio.icons import birthwatch as _icon_birthwatch
from pixel_studio.icons import apex as _icon_apex
from pixel_studio.icons import airscope as _icon_airscope
from pixel_studio.icons import glucoguard as _icon_glucoguard
from pixel_studio.icons import netpulse as _icon_netpulse
from pixel_studio.icons import ayushverse as _icon_ayushverse
from pixel_studio.icons import ayushverse_v2 as _icon_ayushverse_v2
from pixel_studio.icons import sih_research as _icon_sih_research
from pixel_studio.icons import default_repo as _icon_default_repo

ICON_MAP: dict[str, tuple[str, ...]] = {
    'signalkavach': _icon_signalkavach.GRID,
    'medilens': _icon_medilens.GRID,
    'cybersentinel': _icon_cybersentinel.GRID,
    'gardi_plan': _icon_gardi_plan.GRID,
    'paisakavach': _icon_paisakavach.GRID,
    'birthwatch': _icon_birthwatch.GRID,
    'apex': _icon_apex.GRID,
    'airscope': _icon_airscope.GRID,
    'glucoguard': _icon_glucoguard.GRID,
    'netpulse': _icon_netpulse.GRID,
    'ayushverse': _icon_ayushverse.GRID,
    'ayushverse_v2': _icon_ayushverse_v2.GRID,
    'sih_research': _icon_sih_research.GRID,
    'default_repo': _icon_default_repo.GRID,
}

def get_icon_grid(name: str) -> tuple[str, ...]:
    return ICON_MAP.get(name, ICON_MAP["default_repo"])
