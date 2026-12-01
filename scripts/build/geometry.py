"""Procedural organic geometry: tendrils, ribbons, spirals, flow fields.

The animations are built by sampling two related organic states with the exact
same topology, then interpolating their `d` attributes with SMIL. Every path is
deterministic, which keeps the SVG diffable and reproducible.
"""
from __future__ import annotations

import math
import random
from typing import Iterable, Sequence

from .svgkit import n


Point = tuple[float, float]


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_pt(a: Point, b: Point, t: float) -> Point:
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def dist(a: Point, b: Point) -> float:
    return math.hypot(b[0] - a[0], b[1] - a[1])


def unit(v: Point) -> Point:
    m = math.hypot(*v) or 1.0
    return (v[0] / m, v[1] / m)


def normal_at(points: Sequence[Point], i: int) -> Point:
    if i == 0:
        t = unit((points[1][0] - points[0][0], points[1][1] - points[0][1]))
    elif i == len(points) - 1:
        t = unit((points[-1][0] - points[-2][0], points[-1][1] - points[-2][1]))
    else:
        t = unit((points[i + 1][0] - points[i - 1][0], points[i + 1][1] - points[i - 1][1]))
    return (-t[1], t[0])


def catmull_rom(points: Sequence[Point], per_seg: int = 5, closed: bool = False) -> list[Point]:
    """Sample a Catmull-Rom spline, keeping the endpoints stable."""
    pts = list(points)
    if len(pts) < 2:
        return pts
    if closed:
        ext = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        ext = [pts[0]] + pts + [pts[-1]]
    out: list[Point] = []
    segments = len(pts) if closed else len(pts) - 1
    for s in range(segments):
        p0, p1, p2, p3 = ext[s], ext[s + 1], ext[s + 2], ext[s + 3]
        for k in range(per_seg):
            t = k / per_seg
            t2, t3 = t * t, t * t * t
            x = .5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                      + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                      + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = .5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                      + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                      + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not closed:
        out.append(pts[-1])
    return out


def smooth_open(points: Sequence[Point], per_seg: int = 4) -> str:
    pts = catmull_rom(points, per_seg=per_seg, closed=False)
    if not pts:
        return ""
    d = [f"M{n(pts[0][0])} {n(pts[0][1])}"]
    # Catmull-Rom -> cubic Bézier control points.
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{n(c1[0])} {n(c1[1])} {n(c2[0])} {n(c2[1])} {n(p2[0])} {n(p2[1])}")
    return "".join(d)


def smooth_closed(points: Sequence[Point], per_seg: int = 4) -> str:
    pts = catmull_rom(points, per_seg=per_seg, closed=True)
    if not pts:
        return ""
    ext = [pts[-1]] + pts + [pts[0], pts[1]]
    d = [f"M{n(pts[0][0])} {n(pts[0][1])}"]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{n(c1[0])} {n(c1[1])} {n(c2[0])} {n(c2[1])} {n(p2[0])} {n(p2[1])}")
    d.append("Z")
    return "".join(d)


def width_profile(count: int, base: float, tip: float = 1.2, bias: float = 1.65,
                  belly: float = .18) -> list[float]:
    """A tapered width curve with a slight organic belly."""
    out = []
    for i in range(count):
        t = i / max(1, count - 1)
        w = base * ((1 - t) ** bias) + tip
        w *= 1 + belly * math.sin(math.pi * t)
        out.append(w)
    return out


def ribbon_polygon(spine: Sequence[Point], widths: Sequence[float]) -> list[Point]:
    left, right = [], []
    for i, p in enumerate(spine):
        nx, ny = normal_at(spine, i)
        w = widths[i] / 2
        left.append((p[0] + nx * w, p[1] + ny * w))
        right.append((p[0] - nx * w, p[1] - ny * w))
    return left + list(reversed(right))


def ribbon_path(spine: Sequence[Point], widths: Sequence[float]) -> str:
    poly = ribbon_polygon(spine, widths)
    return smooth_closed(poly, per_seg=2)


def tendril_anchors(base: Point, angle: float, length: float, curl: float,
                    rng: random.Random, wobble: float = .22,
                    segments: int = 5) -> list[Point]:
    """Generate a flowing centreline from a base point."""
    pts = [base]
    a = angle
    step = length / segments
    x, y = base
    for i in range(segments):
        a += curl / segments + rng.uniform(-wobble, wobble)
        x += math.cos(a) * step * rng.uniform(.82, 1.18)
        y += math.sin(a) * step * rng.uniform(.82, 1.18)
        pts.append((x, y))
    return pts


def state_pair(anchors_a: Sequence[Point], anchors_b: Sequence[Point],
               base_width: float, samples: int = 12,
               tip_width: float = 1.1) -> tuple[str, str, str, str]:
    """Return (ribbon A, ribbon B, vein A, vein B) with matching topology."""
    sa = catmull_rom(anchors_a, per_seg=max(2, samples // max(1, len(anchors_a) - 1)))
    sb = catmull_rom(anchors_b, per_seg=max(2, samples // max(1, len(anchors_b) - 1)))
    wa = width_profile(len(sa), base_width, tip_width)
    wb = width_profile(len(sb), base_width, tip_width)
    return ribbon_path(sa, wa), ribbon_path(sb, wb), smooth_open(sa), smooth_open(sb)


def morph_animation(d0: str, d1: str, dur: float, begin: float = 0.0,
                    spline: str = ".42 0 .58 1") -> str:
    return (
        f'<animate attributeName="d" values="{d0};{d1};{d0}" keyTimes="0;.5;1" '
        f'calcMode="spline" keySplines="{spline};{spline}" dur="{n(dur)}s" '
        f'begin="{n(begin)}s" repeatCount="indefinite"/>'
    )


def dash_pulse(dur: float, begin: float, dash: str = "26 340", offset: float = 380) -> str:
    return (
        f'<animate attributeName="stroke-dashoffset" values="{n(offset)};0" '
        f'dur="{n(dur)}s" begin="{n(begin)}s" repeatCount="indefinite"/>'
    )


def organic_tendril(rng: random.Random, base: Point, angle: float, length: float,
                    width: float, curl: float = .9, wobble: float = .22,
                    segments: int = 5, samples: int = 12) -> dict:
    """Build a two-state tendril; both states share topology."""
    a = tendril_anchors(base, angle, length, curl, rng, wobble, segments)
    b = [
        p if i == 0 else (
            p[0] + rng.uniform(-wobble * length / segments * .9, wobble * length / segments * .9),
            p[1] + rng.uniform(-wobble * length / segments * .9, wobble * length / segments * .9),
        )
        for i, p in enumerate(a)
    ]
    ra, rb, va, vb = state_pair(a, b, width, samples=samples)
    return {"a": ra, "b": rb, "va": va, "vb": vb, "length": length,
            "phase": rng.random(), "width": width}


def spiral_anchors(cx: float, cy: float, start_angle: float, start_r: float,
                   end_r: float, turns: float, drift: float,
                   rng: random.Random, steps: int = 6) -> list[Point]:
    pts = []
    for i in range(steps + 1):
        t = i / steps
        ang = start_angle + turns * math.tau * t + drift * t
        r = lerp(start_r, end_r, t) + rng.uniform(-5, 5) * math.sin(math.pi * t)
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    return pts


def state_pair_direct(anchors_a: Sequence[Point], anchors_b: Sequence[Point],
                      base_width: float, samples: int = 14,
                      tip_width: float = .8) -> tuple[str, str, str, str]:
    sa = catmull_rom(anchors_a, per_seg=max(2, samples // max(1, len(anchors_a) - 1)))
    sb = catmull_rom(anchors_b, per_seg=max(2, samples // max(1, len(anchors_b) - 1)))
    wa = width_profile(len(sa), base_width, tip_width, bias=1.4, belly=.28)
    wb = width_profile(len(sb), base_width, tip_width, bias=1.4, belly=.28)
    return ribbon_path(sa, wa), ribbon_path(sb, wb), smooth_open(sa), smooth_open(sb)


def seeded_points(rng: random.Random, count: int, w: float, h: float,
                  pad: float = 20) -> list[Point]:
    return [(rng.uniform(pad, w - pad), rng.uniform(pad, h - pad)) for _ in range(count)]


def curve_between(a: Point, b: Point, bend: float = .2) -> str:
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    cx, cy = mx - dy * bend, my + dx * bend
    return f"M{n(a[0])} {n(a[1])}Q{n(cx)} {n(cy)} {n(b[0])} {n(b[1])}"
