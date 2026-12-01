"""Text-to-path engineering: deterministic vector type, no font dependency at runtime."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from .svgkit import n

ROOT = Path(__file__).resolve().parents[2]
FONT_DIR = ROOT / "scripts" / "fonts"


def _num(v: float) -> str:
    return n(v, 2)


class DisplayFont:
    """A small, focused text-to-SVG-path engine.

    Composite glyphs are decomposed, quadratic curves are kept as Q commands,
    and coordinates are rounded to keep the final SVG lean.
    """

    def __init__(self, path: str | Path, axes: dict[str, float] | None = None):
        self.file_path = str(path)
        self.font = TTFont(self.file_path)
        if axes and "fvar" in self.font:
            self.font = instantiateVariableFont(self.font, axes)
        self.glyph_set = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upem = self.font["head"].unitsPerEm
        self.hmtx = self.font["hmtx"]

    @lru_cache(maxsize=256)
    def _glyph_commands(self, char: str):
        glyph_name = self.cmap.get(ord(char))
        if glyph_name is None:
            return (), 0
        pen = DecomposingRecordingPen(self.glyph_set)
        self.glyph_set[glyph_name].draw(pen)
        advance = self.hmtx[glyph_name][0]
        return tuple(pen.value), advance

    def measure(self, text: str, size: float, tracking: float = 0.0) -> float:
        scale = size / self.upem
        width = 0.0
        for ch in text:
            _, adv = self._glyph_commands(ch)
            width += adv * scale + tracking
        return max(0.0, width - tracking)

    def path(self, text: str, size: float, x: float = 0, y: float = 0,
             tracking: float = 0.0, anchor: str = "start") -> tuple[str, float]:
        width = self.measure(text, size, tracking)
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        scale = size / self.upem
        cursor = x
        out: list[str] = []
        contour_start = None
        current = None

        def px(v):
            return cursor + v * scale

        def py(v):
            return y - v * scale

        for ch in text:
            commands, advance = self._glyph_commands(ch)
            for op, args in commands:
                if op == "moveTo":
                    (p,) = args
                    current = (p[0], p[1])
                    contour_start = current
                    out.append(f"M{_num(px(p[0]))} {_num(py(p[1]))}")
                elif op == "lineTo":
                    (p,) = args
                    current = (p[0], p[1])
                    out.append(f"L{_num(px(p[0]))} {_num(py(p[1]))}")
                elif op == "qCurveTo":
                    pts = list(args)
                    # TrueType can encode a run of off-curve points with implied
                    # on-curve midpoints. Expand it into plain SVG Q segments.
                    if pts[-1] is None:
                        pts[-1] = contour_start
                    off = pts[:-1]
                    end = pts[-1]
                    for i, ctrl in enumerate(off):
                        if i < len(off) - 1:
                            nxt = off[i + 1]
                            endpoint = ((ctrl[0] + nxt[0]) / 2, (ctrl[1] + nxt[1]) / 2)
                        else:
                            endpoint = end
                        out.append(
                            f"Q{_num(px(ctrl[0]))} {_num(py(ctrl[1]))} "
                            f"{_num(px(endpoint[0]))} {_num(py(endpoint[1]))}"
                        )
                        current = endpoint
                elif op == "curveTo":
                    for i in range(0, len(args), 3):
                        c1, c2, end = args[i:i + 3]
                        out.append(
                            f"C{_num(px(c1[0]))} {_num(py(c1[1]))} "
                            f"{_num(px(c2[0]))} {_num(py(c2[1]))} "
                            f"{_num(px(end[0]))} {_num(py(end[1]))}"
                        )
                        current = end
                elif op == "closePath":
                    out.append("Z")
                    current = contour_start
            cursor += advance * scale + tracking
        return "".join(out), width


ARCHIVO = DisplayFont(FONT_DIR / "Archivo-variable.ttf", {"wght": 820, "wdth": 114})
SERIF = DisplayFont(FONT_DIR / "InstrumentSerif-Italic.ttf")
SCRIPT = DisplayFont(FONT_DIR / "MrsSaintDelafield-Regular.ttf")
