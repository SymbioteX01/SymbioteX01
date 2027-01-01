"""Alpha compositing and color adjustment helpers."""
from __future__ import annotations

RGBA = tuple[int, int, int, int]


def blend_pixel(dst: RGBA, src: RGBA) -> RGBA:
    sr, sg, sb, sa = src
    if sa >= 255:
        return (sr, sg, sb, 255)
    if sa <= 0:
        return dst
    dr, dg, db, da = dst
    af = sa / 255.0
    inv = 1.0 - af
    out_r = int(round(sr * af + dr * inv))
    out_g = int(round(sg * af + dg * inv))
    out_b = int(round(sb * af + db * inv))
    out_a = int(round(sa + da * inv))
    return (out_r, out_g, out_b, min(255, out_a))


def lerp_color(a: RGBA, b: RGBA, t: float) -> RGBA:
    t = max(0.0, min(1.0, t))
    return (
        int(round(a[0] + (b[0] - a[0]) * t)),
        int(round(a[1] + (b[1] - a[1]) * t)),
        int(round(a[2] + (b[2] - a[2]) * t)),
        int(round(a[3] + (b[3] - a[3]) * t)),
    )


def darken(color: RGBA, factor: float = 0.8) -> RGBA:
    return (
        max(0, int(round(color[0] * factor))),
        max(0, int(round(color[1] * factor))),
        max(0, int(round(color[2] * factor))),
        color[3],
    )
