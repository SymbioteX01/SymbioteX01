"""SYMBIOTEX design token set. One palette, one voice."""
from __future__ import annotations

# Core brand
BLACK = "#000000"
VOID = "#020203"
INK = "#050506"
PANEL = "#08080A"
PANEL_2 = "#0C0C0F"
LINE = "#232328"
LINE_SOFT = "#17171B"

# Organic / blood
DEEP = "#8B0000"
BLOOD = "#B0000A"
RED = "#E50914"
HOT = "#FF2A1A"
EMBER = "#5A0509"

# Metal
SILVER = "#C0C0C0"
SILVER_BRIGHT = "#EEF0F3"
SILVER_DIM = "#7B7F87"
WHITE = "#F7F8FA"
DIM = "#6A6E76"

# Type stacks
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,'DejaVu Sans Mono',monospace"
DISPLAY = "'Archivo','Helvetica Neue',Arial,sans-serif"
SERIF = "'Instrument Serif',Georgia,'Times New Roman',serif"


def rgba(hex_color: str, alpha: float) -> str:
    """Return an SVG-friendly rgba() string from #RRGGBB."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha:g})"
