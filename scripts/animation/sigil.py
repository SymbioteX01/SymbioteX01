"""True-static SYMBIOTEX sigil fallback.

The Phase 1 ``symbiotex-sigil-static.svg`` is kept untouched: despite its name
it still contains SMIL. This module produces a genuinely static 900 x 900
fallback at ``assets/logo/symbiotex-sigil-still.svg`` with zero animation
elements, built from the same determinism rules as the motion scenes.
"""
from __future__ import annotations

import math
from pathlib import Path

from scripts.animation.config import Bounds, TendrilConfig
from scripts.animation.scenes.common import brand_defs, dust
from scripts.animation.states import fixed_state
from scripts.animation.tendril import build_tendril_tree
from scripts.build.geometry import smooth_closed
from scripts.build.palette import (BLACK, BLOOD, DEEP, HOT, LINE, RED, SILVER,
                                   SILVER_BRIGHT, SILVER_DIM, WHITE)
from scripts.build.svgkit import (brackets, circle, doc, label, linear_gradient,
                                  n, path, radial_gradient, rect)
from scripts.build.typography import ARCHIVO

SIZE = 900
SEED_A = "SX-SIGIL-STILL-A"
SEED_B = "SX-SIGIL-STILL-B"
PREFIX = "ss"


def _config(seed: str, *, long: bool) -> TendrilConfig:
    return TendrilConfig(
        root_seed=seed,
        bounds=Bounds(SIZE, SIZE, 26),
        origin=(SIZE / 2, SIZE / 2),
        base_angle=math.radians(-90.0),
        depth=3,
        children_min=2,
        children_max=2,
        length_min=196.0 if long else 166.0,
        length_max=286.0 if long else 238.0,
        base_width=21.0 if long else 17.0,
        tip_width=.6,
        taper_bias=1.5,
        belly=.3,
        curl=.74 if long else .92,
        wobble=.12,
        branch_angle_min=.3,
        branch_angle_max=1.0,
        length_decay_min=.7,
        length_decay_max=.88,
        width_decay_min=.72,
        width_decay_max=.88,
        segments=5,
        samples_per_segment=6,
        growth_duration=.5,
        growth_decay=.87,
        growth_jitter=.03,
        max_branches=20,
        max_points=7000,
        max_attempts=40,
        min_branch_length=12.0,
        min_branch_width=.6,
        safe_margin=5.0,
    )


def _arm(prefix: str, seed: str, tag: str, *, long: bool) -> tuple[str, str]:
    tree = build_tendril_tree(_config(seed, long=long))
    paths: list[str] = []
    for index, node in enumerate(tree.nodes()):
        state = fixed_state(node, 1.0, 9)
        paths.append(
            f'<path d="{state.ribbon}" fill="url(#{prefix}-flesh)" '
            f'stroke="#6C0A10" stroke-width=".58"/>'
        )
        paths.append(
            f'<path d="{state.vein}" fill="none" stroke="url(#{prefix}-vein)" '
            f'stroke-width="{n(1.15 if node.depth < 2 else .8)}" '
            f'opacity="{n(.68 - node.depth * .04)}" stroke-linecap="round"/>'
        )
    arm_id = f"{prefix}-arm-{tag}"
    return f'<g id="{arm_id}">' + "".join(paths) + '</g>', arm_id


def build() -> str:
    prefix = PREFIX
    defs = brand_defs(prefix)
    defs += (
        radial_gradient(
            f"{prefix}-core",
            [(0, "#FFF4EF", None), (.1, "#FF7C68", None), (.32, RED, None),
             (.68, "#5B0208", None), (1, "#140001", None)],
        )
        + radial_gradient(
            f"{prefix}-membrane",
            [(0, "#0A0A0C", .98), (.55, "#050506", .96), (1, BLACK, .9)],
        )
        + f'<path id="{prefix}-word" d="'
        + ARCHIVO.path("SYMBIOTEX", 34, 0, 0, tracking=9.6)[0]
        + '"/>'
    )
    arm_a, id_a = _arm(prefix, SEED_A, "a", long=True)
    arm_b, id_b = _arm(prefix, SEED_B, "b", long=False)
    defs += arm_a + arm_b

    body = [rect(0, 0, SIZE, SIZE, fill=BLACK)]
    body.append(circle(450, 450, 430, fill=f"url(#{prefix}-bloom)", opacity=.24))
    body.append(circle(450, 450, 402, fill="none", stroke=LINE, sw=.55,
                       opacity=.45))
    body.append(circle(450, 450, 332, fill="none", stroke=SILVER_DIM, sw=.75,
                       opacity=.48))
    body.append(circle(450, 450, 326, fill="none", stroke=RED, sw=.45,
                       opacity=.18, extra='stroke-dasharray="2 17"'))
    body.append(circle(450, 450, 252, fill="none", stroke=LINE, sw=.5,
                       opacity=.34))
    body.append(circle(450, 450, 178, fill="none", stroke=SILVER, sw=.55,
                       opacity=.34))

    # Eight arms: two seeds alternate around the axis so the wreath reads as
    # grown rather than mechanically mirrored.
    rotations = (
        (0, id_a, .95), (45, id_b, .78), (90, id_a, .82), (135, id_b, .72),
        (180, id_a, .95), (225, id_b, .78), (270, id_a, .82), (315, id_b, .72),
    )
    for angle, arm_id, opacity in rotations:
        body.append(
            f'<use href="#{arm_id}" transform="rotate({angle} 450 450)" '
            f'opacity="{n(opacity)}"/>'
        )

    # Outer calibration ticks.
    ticks = []
    for index in range(72):
        angle = math.tau * index / 72
        inner = 340 if index % 6 else 332
        outer = 350 if index % 6 else 360
        x1 = 450 + math.cos(angle) * inner
        y1 = 450 + math.sin(angle) * inner
        x2 = 450 + math.cos(angle) * outer
        y2 = 450 + math.sin(angle) * outer
        ticks.append(f"M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}")
    body.append(path("".join(ticks), stroke=SILVER_DIM, sw=.6, opacity=.35))

    # Central vertical slit, the still counterpart to the animated eye.
    anchor = []
    for index in range(18):
        angle = math.tau * index / 18
        radius = 178 + (10 if index % 2 else 0)
        anchor.append((450 + math.cos(angle) * radius * .9,
                       450 + math.sin(angle) * radius * 1.05))
    membrane = smooth_closed(anchor, per_seg=3)
    body.append(path(membrane, fill=f"url(#{prefix}-membrane)",
                     stroke="#3D4048", sw=.8, opacity=.98))
    body.append(path(membrane, fill="none", stroke=SILVER, sw=.55, opacity=.18))
    body.append(circle(450, 450, 168, fill="none", stroke=RED, sw=.5,
                       opacity=.28, extra='stroke-dasharray="24 9 5 14"'))
    body.append(circle(450, 450, 136, fill="none", stroke=HOT, sw=.5,
                       opacity=.18, extra='stroke-dasharray="9 7 2 11"'))
    body.append(circle(450, 450, 118, fill=f"url(#{prefix}-core)", opacity=.38))
    body.append(
        f'<ellipse cx="450" cy="450" rx="39" ry="124" fill="url(#{prefix}-core)" '
        f'filter="url(#{prefix}-redglow)" opacity=".94"/>'
    )
    body.append(
        f'<ellipse cx="450" cy="450" rx="5.2" ry="111" fill="#FFF6F0" '
        f'opacity=".92" filter="url(#{prefix}-redglow)"/>'
    )
    body.append(f'<ellipse cx="450" cy="450" rx="1.6" ry="28" fill="#FFFFFF"/>')
    body.append(f'<ellipse cx="450" cy="450" rx="1.1" ry="9" fill="#FFFFFF" opacity=".9"/>')
    body.append(path("M236 450H664M450 236V664", stroke=RED, sw=.5, opacity=.26,
                     extra='stroke-dasharray="1 9"'))

    # Typography and static-fallback identification.
    word_path, word_width = ARCHIVO.path("SYMBIOTEX", 34, 0, 0, tracking=9.6)
    word_x = 450 - word_width / 2
    body.append(label(450, 58, "SIGIL / STATIC", 9.4, RED, anchor="middle",
                      tracking=4.2, opacity=.82))
    body.append(label(450, 80, "TRUE STATIC FALLBACK / ZERO SMIL", 8.4,
                      SILVER_DIM, anchor="middle", tracking=2.8, opacity=.66))
    body.append(f'<use href="#{prefix}-word" transform="translate({n(word_x)} 812)" '
                f'fill="url(#{prefix}-chrome)"/>')
    body.append(label(450, 844, "ORGANIC MOTION ENGINE", 9.4, RED,
                      anchor="middle", tracking=4.0, opacity=.9))
    body.append(label(450, 868, "900 X 900 / GENERATED / NO RUNTIME JAVASCRIPT",
                      8.2, SILVER_DIM, anchor="middle", tracking=2.3, opacity=.6))
    body.append(brackets(SIZE, SIZE, 28, 34, SILVER, .18, .7))
    body.append(dust(__import__("random").Random(31), SIZE, SIZE, 44,
                     x_min=60, y_min=60, x_max=840, y_max=840))
    return doc(
        SIZE, SIZE,
        "SYMBIOTEX static sigil",
        "A true static SYMBIOTEX sigil: eight procedural tendril arms orbit a "
        "crimson vertical slit, with the chrome wordmark below and zero SMIL.",
        defs, "".join(body),
        extra='preserveAspectRatio="xMidYMid meet"',
    )


def write(output: Path | None = None) -> Path:
    root = Path(__file__).resolve().parents[2]
    target = output or (root / "assets" / "logo" / "symbiotex-sigil-still.svg")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(build().encode("utf-8"))
    return target


__all__ = ["SIZE", "SEED_A", "SEED_B", "build", "write"]
