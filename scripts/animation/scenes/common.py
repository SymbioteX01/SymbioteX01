"""Shared scene primitives for the SYMBIOTEX organic motion engine.

Scenes are pure functions of their configuration, seed and a normalized
timeline. Animated and still variants share exactly the same geometry; the
still compiler simply omits every SMIL element and evaluates the freeze state.

The helpers here deliberately emit plain SVG presentation attributes. GitHub
serves README SVGs inside an ``<img>``: no scripts, no external CSS, no runtime
JavaScript.
"""
from __future__ import annotations

import hashlib
import math
import random
from dataclasses import dataclass
from typing import Sequence

from scripts.animation.config import Point
from scripts.animation.morph import PathMorphError, morph_animation
from scripts.animation.rng import stream
from scripts.animation.tendril import TendrilNode
from scripts.build import svgkit
from scripts.build.palette import (BLACK, BLOOD, DEEP, DIM, HOT, LINE, RED,
                                   SILVER, SILVER_BRIGHT, SILVER_DIM, WHITE)
from scripts.build.svgkit import (blur_filter, brackets, circle, doc, esc,
                                  glow_filter, label, line, linear_gradient, n,
                                  path, radial_gradient, rect)
from scripts.build.typography import ARCHIVO

MONO_TRACK = 2.6


@dataclass(frozen=True)
class SceneSpec:
    """Stable metadata shared by the builder, tests and manifests."""

    key: str
    width: int
    height: int
    title: str
    description: str
    duration: float
    fps: float
    gif_width: int
    seed: str
    freeze_phase: float = 0.5

    def __post_init__(self) -> None:
        if not self.key or not self.seed:
            raise ValueError("scene key and seed cannot be empty")
        if self.width <= 0 or self.height <= 0:
            raise ValueError("scene dimensions must be positive")
        if self.duration <= 0 or self.fps <= 0:
            raise ValueError("duration and fps must be positive")
        if not 320 <= self.gif_width <= self.width:
            raise ValueError("gif_width must be between 320 and the scene width")
        if not 0.0 <= self.freeze_phase < 1.0:
            raise ValueError("freeze_phase must be inside [0, 1)")

    @property
    def svg_name(self) -> str:
        return f"{self.key}.svg"

    @property
    def still_name(self) -> str:
        return f"{self.key}-still.svg"

    @property
    def gif_name(self) -> str:
        return f"{self.key}.gif"

    @property
    def frame_count(self) -> int:
        return int(round(self.duration * self.fps))

    @property
    def frame_duration_ms(self) -> int:
        return int(round(1000.0 / self.fps))

    @property
    def loop_duration(self) -> float:
        return self.frame_count / self.fps

    @property
    def gif_height(self) -> int:
        return int(round(self.gif_width * self.height / self.width))


def stable_phase(seed: str, label: str) -> float:
    digest = hashlib.sha256(f"{seed}\0{label}".encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") / float(1 << 64)


def text_outline(text: str, size: float, x: float, y: float, fill: str,
                 tracking: float = 0.0, anchor: str = "start",
                 opacity: float = 1.0, extra: str = "") -> tuple[str, float]:
    """Outline Archivo text so motion assets render identically everywhere."""
    d, width = ARCHIVO.path(text, size, x, y, tracking=tracking, anchor=anchor)
    return path(d, fill=fill, opacity=opacity, extra=extra), width


def micro_text(text: str, size: float, x: float, y: float, fill: str = SILVER_DIM,
               tracking: float = 2.4, anchor: str = "start",
               opacity: float = .72) -> tuple[str, float]:
    return text_outline(text.upper(), size, x, y, fill, tracking, anchor, opacity)


def brand_defs(prefix: str, *, chrome: bool = True, bloom: bool = True) -> str:
    """Gradients and static filters shared by the three motion scenes."""
    parts = [
        linear_gradient(
            f"{prefix}-flesh",
            [
                (0, "#3D4048", None), (.11, "#191B20", None),
                (.36, "#090A0C", None), (.56, "#0A0203", None),
                (.78, "#320408", None), (1, "#5C0910", None),
            ],
            x1=0, y1=0, x2=.68, y2=1,
        ),
        linear_gradient(
            f"{prefix}-rim",
            [
                (0, "#C3C8D0", None), (.22, "#555961", None),
                (.5, "#1B1C21", None), (.78, "#5B0A10", None),
                (1, "#220304", None),
            ],
            x1=0, y1=0, x2=1, y2=1,
        ),
        linear_gradient(
            f"{prefix}-vein",
            [
                (0, "#FFB4A8", None), (.14, "#FF2A1A", None),
                (.5, "#C10A13", None), (.82, "#550207", None),
                (1, "#220103", None),
            ],
            x1=0, y1=0, x2=1, y2=0,
        ),
        linear_gradient(
            f"{prefix}-silver",
            [
                (0, "#F4F6F9", None), (.3, "#C4C9D1", None),
                (.58, "#737981", None), (1, "#2A2D33", None),
            ],
            x1=0, y1=0, x2=1, y2=1,
        ),
        radial_gradient(
            f"{prefix}-socket",
            [
                (0, "#FF5A45", .96), (.16, "#E50914", .82),
                (.44, "#6A0309", .58), (.76, "#140002", .28),
                (1, "#000000", 0),
            ],
        ),
        radial_gradient(
            f"{prefix}-iris",
            [
                (0, "#FFF0E9", None), (.09, "#FF9B87", None),
                (.26, "#E50914", None), (.58, "#6B0208", None),
                (1, "#120001", None),
            ],
        ),
        radial_gradient(
            f"{prefix}-eyehalo",
            [(0, RED, .5), (.45, DEEP, .22), (.78, "#2A0003", .08), (1, BLACK, 0)],
        ),
        glow_filter(f"{prefix}-redglow", 5.5, RED, .85),
        glow_filter(f"{prefix}-softred", 11, DEEP, .55),
        blur_filter(f"{prefix}-blur", 26),
    ]
    if bloom:
        parts.append(radial_gradient(
            f"{prefix}-bloom",
            [(0, RED, .6), (.32, DEEP, .32), (.72, "#2A0003", .12), (1, BLACK, 0)],
        ))
    if chrome:
        parts.append(linear_gradient(
            f"{prefix}-chrome",
            [
                (0, "#F7F8FA", None), (.2, "#D3D8DF", None),
                (.43, "#7E858E", None), (.5, "#5B616A", None),
                (.525, "#FFFFFF", None), (.58, "#CED3DA", None),
                (.79, "#8A9099", None), (1, "#3B3F46", None),
            ],
            x1=0, y1=0, x2=0, y2=1,
        ))
    return "".join(parts)


def vignette(prefix: str, w: int, h: int) -> tuple[str, str]:
    gid = f"{prefix}-vignette"
    d = radial_gradient(
        gid,
        [(0, BLACK, 0), (.62, BLACK, .06), (.86, BLACK, .55), (1, BLACK, .9)],
        cx=.5, cy=.5, r=.74,
    )
    return d, rect(0, 0, w, h, fill=f"url(#{gid})")


def atmosphere(prefix: str, w: int, h: int, cx: float, cy: float,
               radius: float, opacity: float = .32) -> str:
    return (
        circle(cx, cy, radius, fill=f"url(#{prefix}-bloom)", opacity=n(opacity))
        + circle(cx, cy, radius * .58, fill=f"url(#{prefix}-bloom)", opacity=n(opacity * .72))
    )


def dust(rng: random.Random, w: int, h: int, count: int, *,
         x_min: float = 0, x_max: float | None = None,
         y_min: float = 0, y_max: float | None = None) -> str:
    x_max = w if x_max is None else x_max
    y_max = h if y_max is None else y_max
    out: list[str] = []
    for index in range(count):
        x = rng.uniform(x_min, x_max)
        y = rng.uniform(y_min, y_max)
        radius = rng.uniform(.45, 1.55) if index % 5 else rng.uniform(1.2, 2.1)
        fill = SILVER if index % 4 else RED
        opacity = rng.uniform(.1, .42) if index % 4 else rng.uniform(.18, .55)
        out.append(circle(x, y, radius, fill=fill, opacity=n(opacity)))
    return "".join(out)


def drift_motes(prefix: str, rng: random.Random, w: int, h: int,
                count: int, animated: bool) -> str:
    """A small number of slow spores. Never an unbounded particle system."""
    out: list[str] = []
    for index in range(count):
        x = rng.uniform(w * .48, w * .98)
        y = rng.uniform(h * .08, h * .94)
        radius = rng.uniform(.8, 1.8)
        dx = rng.uniform(-7, 7)
        dy = rng.uniform(-16, -5)
        dur = rng.uniform(9.0, 15.0)
        begin = -rng.uniform(0, dur)
        fill = RED if index % 3 == 0 else SILVER
        opacity = rng.uniform(.22, .5)
        if animated:
            out.append(
                f'<g opacity="{n(opacity)}"><circle cx="{n(x)}" cy="{n(y)}" r="{n(radius)}" fill="{fill}"/>'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="0 0;{n(dx)} {n(dy)};0 0" dur="{n(dur, 2)}s" begin="{n(begin, 2)}s" '
                f'repeatCount="indefinite"/></g>'
            )
        else:
            out.append(circle(x, y, radius, fill=fill, opacity=n(opacity)))
    return "".join(out)


def corner_hud(w: int, h: int, left: str, right: str) -> str:
    return (
        label(42, 42, left.upper(), 9.2, SILVER_DIM, tracking=3.1, opacity=.7)
        + label(w - 42, 42, right.upper(), 9.2, SILVER_DIM, anchor="end",
                tracking=3.1, opacity=.7)
        + path(f"M42 54H{w * .23:g}M{w - 42 - w * .2:g} 54H{w - 42}", stroke=LINE, sw=.7, opacity=.55)
        + brackets(w, h, 24, 30, SILVER, .18, .7)
    )


def path_definition(path_id: str, d: str, animation: str = "") -> str:
    if animation:
        return f'<path id="{esc(path_id)}" d="{d}">{animation}</path>'
    return f'<path id="{esc(path_id)}" d="{d}"/>'


def use_path(path_id: str, *, fill: str = "none", stroke: str = "none",
             width: float = 1, opacity: float = 1, extra: str = "") -> str:
    return (
        f'<use href="#{esc(path_id)}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{n(width)}" opacity="{n(opacity)}" {extra}/>'
    )


def morph_definition(path_id: str, states: Sequence[str], key_times: Sequence[float],
                     duration: float, begin: float, animated: bool,
                     freeze_index: int = 0) -> str:
    """Emit a safe path morph, falling back to a single valid pose.

    Incompatible geometry is never forced into a ``d`` animation. The scene
    still renders; it simply holds the freeze pose instead of breaking.
    """
    if not animated or len(states) < 2:
        return path_definition(path_id, states[freeze_index])
    try:
        animation = morph_animation(
            states, duration, key_times=key_times, easing="smooth", begin=begin,
        )
    except PathMorphError:
        animation = ""
    if not animation:
        return path_definition(path_id, states[freeze_index])
    return path_definition(path_id, states[0], animation)


def opacity_animation(values: Sequence[float], duration: float, begin: float,
                      key_times: Sequence[float] | None = None) -> str:
    if key_times is None:
        key_times = [index / (len(values) - 1) for index in range(len(values))]
    spline = ".42 0 .58 1"
    splines = ";".join([spline] * (len(values) - 1))
    return (
        f'<animate attributeName="opacity" values="{";".join(n(value, 3) for value in values)}" '
        f'keyTimes="{";".join(n(value, 4) for value in key_times)}" '
        f'calcMode="spline" keySplines="{splines}" dur="{n(duration, 3)}s" '
        f'begin="{n(begin, 3)}s" repeatCount="indefinite"/>'
    )


def rotate_animation(values: str, duration: float, begin: float = 0.0) -> str:
    return (
        f'<animateTransform attributeName="transform" type="rotate" values="{values}" '
        f'dur="{n(duration, 2)}s" begin="{n(begin, 2)}s" repeatCount="indefinite"/>'
    )


def eye_core(prefix: str, cx: float, cy: float, scale: float, *,
             animated: bool, freeze_phase: float = .5,
             tilt: float = -7.0) -> tuple[str, str]:
    """A symbiote eye: torn membrane, crimson socket, vertical slit.

    Uses only static filters. The animated variant moves the pupil, the halo
    and one broken iris ring; the still variant contains no SMIL.
    """
    rng = stream(f"{prefix}:eye", "membrane")
    anchors: list[Point] = []
    for index in range(16):
        angle = math.tau * index / 16 + rng.uniform(-.035, .035)
        radius = rng.uniform(127, 146) * scale
        anchors.append((
            cx + math.cos(angle) * radius * .99,
            cy + math.sin(angle) * radius * .77,
        ))
    from scripts.build.geometry import smooth_closed
    membrane = smooth_closed(anchors, per_seg=3)
    socket = smooth_closed([
        (cx - 112 * scale, cy + 6 * scale),
        (cx - 76 * scale, cy - 58 * scale),
        (cx - 18 * scale, cy - 75 * scale),
        (cx + 48 * scale, cy - 66 * scale),
        (cx + 108 * scale, cy - 8 * scale),
        (cx + 78 * scale, cy + 57 * scale),
        (cx + 16 * scale, cy + 77 * scale),
        (cx - 50 * scale, cy + 64 * scale),
    ], per_seg=3)

    def e(attr: str, value: str) -> str:
        return f'{attr}="{value}"'

    def ellipse(rx: float, ry: float, fill: str, *, opacity: float = 1,
                extra: str = "") -> str:
        return (
            f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(rx)}" ry="{n(ry)}" '
            f'fill="{fill}" opacity="{n(opacity)}" {extra}/>'
        )

    body: list[str] = [
        path(membrane, fill="#050506", stroke="#3D4048", sw=.75, opacity=.98),
        path(membrane, fill="none", stroke="#8A9099", sw=.55, opacity=.2),
        path(membrane, fill="none", stroke=RED, sw=.65, opacity=.16,
             extra='stroke-dasharray="2 13"'),
        f'<g transform="rotate({n(tilt)} {n(cx)} {n(cy)})">',
        path(socket, fill=f"url(#{prefix}-socket)", opacity=.94),
        path(socket, fill="none", stroke="#7B0B10", sw=1.0, opacity=.58),
        path(socket, fill="none", stroke="#C9CED6", sw=.55, opacity=.2),
        circle(cx, cy, 64 * scale, fill="none", stroke=RED, sw=.65, opacity=.45,
               extra='stroke-dasharray="22 8 4 11"'),
    ]
    if animated:
        body.append(
            f'<g transform="translate({n(cx)} {n(cy)})">'
            f'<circle r="{n(64 * scale)}" fill="none" stroke="{RED}" stroke-width=".5" '
            'stroke-dasharray="6 15 2 9" opacity=".38">'
            + rotate_animation("0;360", 46, -3)
            + '</circle></g>'
        )
    else:
        body.append(
            f'<g transform="translate({n(cx)} {n(cy)}) rotate(18)">'
            f'<circle r="{n(64 * scale)}" fill="none" stroke="{RED}" stroke-width=".5" '
            'stroke-dasharray="6 15 2 9" opacity=".38"/></g>'
        )
    body.extend([
        circle(cx, cy, 44 * scale, fill="none", stroke=HOT, sw=.5, opacity=.34,
               extra='stroke-dasharray="9 5 2 8"'),
        circle(cx, cy, 27 * scale, fill=f"url(#{prefix}-iris)", opacity=.82,
               extra=f'filter="url(#{prefix}-softred)"'),
        ellipse(7.6 * scale, 43 * scale, "#020101"),
    ])
    if animated:
        body.append(
            f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(3.2 * scale)}" '
            f'ry="{n(35 * scale)}" fill="#FFF2EC" opacity=".92" '
            f'filter="url(#{prefix}-redglow)">'
            '<animate attributeName="rx" values="3.2;4.8;3.2" dur="7.4s" '
            'begin="-1.6s" repeatCount="indefinite"/></ellipse>'
        )
        body.append(
            f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(3.2 * scale)}" '
            f'ry="{n(35 * scale)}" fill="#FFFFFF" opacity=".5">'
            '<animate attributeName="opacity" values=".3;.82;.3" dur="7.4s" '
            'begin="-1.6s" repeatCount="indefinite"/></ellipse>'
        )
        body.append(
            f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(92 * scale)}" '
            f'fill="url(#{prefix}-eyehalo)" opacity=".16">'
            '<animate attributeName="opacity" values=".1;.24;.1" dur="9.2s" '
            'begin="-4s" repeatCount="indefinite"/></circle>'
        )
    else:
        body.append(ellipse(3.2 * scale, 35 * scale, "#FFF2EC", opacity=.92,
                            extra=f'filter="url(#{prefix}-redglow)"'))
        body.append(ellipse(3.2 * scale, 35 * scale, "#FFFFFF", opacity=.5))
        body.append(circle(cx, cy, 92 * scale, fill=f"url(#{prefix}-eyehalo)", opacity=.16))
    body.extend([
        ellipse(1.25 * scale, 13 * scale, WHITE, opacity=.95),
        path(
            f"M{n(cx - 98 * scale)} {n(cy - 30 * scale)} "
            f"C{n(cx - 64 * scale)} {n(cy - 80 * scale)} {n(cx + 50 * scale)} {n(cy - 84 * scale)} "
            f"{n(cx + 105 * scale)} {n(cy - 26 * scale)}",
            stroke="#CDD2DA", sw=1.0, opacity=.26,
        ),
        path(
            f"M{n(cx - 94 * scale)} {n(cy + 38 * scale)} "
            f"C{n(cx - 50 * scale)} {n(cy + 84 * scale)} {n(cx + 52 * scale)} {n(cy + 84 * scale)} "
            f"{n(cx + 100 * scale)} {n(cy + 30 * scale)}",
            stroke="#5A0A0F", sw=1.7, opacity=.55,
        ),
        '</g>',
    ])
    return "".join(body), membrane


def eye_defs(prefix: str) -> str:
    return (
        radial_gradient(
            f"{prefix}-socket",
            [(0, "#FF5A45", .96), (.16, RED, .82), (.44, "#6A0309", .58),
             (.76, "#140002", .28), (1, BLACK, 0)],
        )
        + radial_gradient(
            f"{prefix}-iris",
            [(0, "#FFF0E9", None), (.09, "#FF9B87", None), (.26, RED, None),
             (.58, "#6B0208", None), (1, "#120001", None)],
        )
        + radial_gradient(
            f"{prefix}-eyehalo",
            [(0, RED, .5), (.45, DEEP, .22), (.78, "#2A0003", .08), (1, BLACK, 0)],
        )
        + glow_filter(f"{prefix}-redglow", 5.5, RED, .85)
        + glow_filter(f"{prefix}-softred", 11, DEEP, .55)
    )


def scene_doc(spec: SceneSpec, defs: str, body: str) -> str:
    return doc(
        spec.width, spec.height, spec.title, spec.description, defs, body,
        extra='preserveAspectRatio="xMidYMid meet"',
    )


def branch_fractions(node: TendrilNode, seed: str, phases: Sequence[float], *,
                     floor: float, gain: float = 1.0,
                     grow: float = .30, hold: float = .52,
                     retract: float = .18) -> list[float]:
    """Map a sequence of global phases to growth fractions for one branch."""
    from scripts.animation.timeline import growth_envelope
    depth_gain = gain * (0.93 ** max(0, node.depth))
    out: list[float] = []
    for phase in phases:
        value = growth_envelope(phase % 1.0, grow, hold, retract) * depth_gain
        out.append(floor + (1.0 - floor) * value)
    return out


def branch_offset(seed: str, node: TendrilNode) -> float:
    return stable_phase(seed, f"offset:{node.path}")


def branch_sway(node: TendrilNode, seed: str, phase: float,
                scale: float = 1.0) -> tuple[float, float]:
    amplitude = (0.055 * node.base_width + .55) * scale
    sway_phase = (stable_phase(seed, f"sway:{node.path}") + phase) % 1.0
    return amplitude, sway_phase
