"""Flagship organic banner: a symbiote coils around a crimson eye."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

from scripts.animation.config import Bounds, TendrilConfig
from scripts.animation.rng import stream
from scripts.animation.scenes.common import (SceneSpec, atmosphere,
                                             branch_fractions, branch_offset,
                                             branch_sway, brand_defs, corner_hud,
                                             drift_motes, dust, eye_core,
                                             micro_text, scene_doc, stable_phase,
                                             text_outline, use_path,
                                             morph_definition, path_definition)
from scripts.animation.states import compact_ribbon, compact_vein, fixed_state
from scripts.animation.tendril import TendrilTree, build_tendril_tree
from scripts.build.geometry import (catmull_rom, ribbon_path, smooth_closed,
                                    smooth_open, width_profile)
from scripts.build.palette import (BLACK, BLOOD, DEEP, HOT, LINE, RED, SILVER,
                                   SILVER_BRIGHT, SILVER_DIM, WHITE)
from scripts.build.svgkit import circle, label, line, n, path, rect
from scripts.build.typography import ARCHIVO

SPEC = SceneSpec(
    key="banner-organic",
    width=1600,
    height=560,
    title="SYMBIOTEX organic motion banner",
    description=(
        "A black symbiote organism with silver rim light and crimson veins coils "
        "around a living crimson eye on a pure black cinematic stage."
    ),
    duration=6.4,
    fps=12.5,
    gif_width=800,
    seed="SX-ORGANIC-BANNER-V1",
    freeze_phase=.5,
)

PREFIX = "ob"
KEY_PHASES = (0.0, 0.5, 1.0)
KEY_TIMES = (0.0, 0.5, 1.0)
SAMPLES = 8
FLOOR = .56


def _config() -> TendrilConfig:
    return TendrilConfig(
        root_seed=SPEC.seed,
        bounds=Bounds(SPEC.width, SPEC.height, 38),
        origin=(1250.0, 486.0),
        base_angle=math.radians(-105.0),
        depth=4,
        children_min=2,
        children_max=3,
        length_min=150.0,
        length_max=210.0,
        base_width=42.0,
        tip_width=.8,
        taper_bias=1.5,
        belly=.30,
        curl=1.06,
        wobble=.14,
        branch_angle_min=.35,
        branch_angle_max=1.15,
        length_decay_min=.64,
        length_decay_max=.82,
        width_decay_min=.64,
        width_decay_max=.84,
        segments=6,
        samples_per_segment=6,
        growth_duration=.50,
        growth_decay=.87,
        growth_jitter=.03,
        max_branches=20,
        max_points=9000,
        max_attempts=32,
        min_branch_length=14.0,
        min_branch_width=.7,
        safe_margin=5.0,
    )


def _upper_config() -> TendrilConfig:
    return TendrilConfig(
        root_seed=SPEC.seed + "-UPPER",
        bounds=Bounds(SPEC.width, SPEC.height, 38),
        origin=(1396.0, 76.0),
        base_angle=math.radians(101.0),
        depth=2,
        children_min=1,
        children_max=2,
        length_min=96.0,
        length_max=148.0,
        base_width=24.0,
        tip_width=.65,
        taper_bias=1.5,
        belly=.28,
        curl=.92,
        wobble=.14,
        branch_angle_min=.38,
        branch_angle_max=1.08,
        length_decay_min=.60,
        length_decay_max=.78,
        width_decay_min=.60,
        width_decay_max=.78,
        segments=5,
        samples_per_segment=6,
        growth_duration=.5,
        growth_decay=.86,
        growth_jitter=.03,
        max_branches=8,
        max_points=3000,
        max_attempts=30,
        min_branch_length=14.0,
        min_branch_width=.7,
        safe_margin=5.0,
    )


@dataclass(frozen=True)
class _Branch:
    index: int
    node: object
    ribbon_id: str
    vein_id: str
    opacity: float
    major: bool


def _build_tree(tree: TendrilTree, prefix: str, animated: bool,
                specs: SceneSpec, floor: float,
                animate_depth: int = 2,
                palette_prefix: str | None = None) -> tuple[str, str, list[_Branch]]:
    """Return (defs, far uses, branch metadata) for one tendril tree."""
    palette = palette_prefix or prefix
    defs: list[str] = []
    far: list[str] = []
    branches: list[_Branch] = []
    for index, node in enumerate(tree.nodes()):
        offset = branch_offset(specs.seed, node)
        # Bind each branch to a phase-shifted copy of the growth envelope.
        phases = [(phase + offset) % 1.0 for phase in KEY_PHASES]
        fractions = branch_fractions(node, specs.seed, phases, floor=floor)
        amplitudes = [
            branch_sway(node, specs.seed, phase)[0] for phase in phases
        ]
        sway_phases = [
            branch_sway(node, specs.seed, phase)[1] for phase in phases
        ]
        states = [
            fixed_state(node, fraction, SAMPLES, sway=sway, sway_phase=sway_phase)
            for fraction, sway, sway_phase in zip(fractions, amplitudes, sway_phases)
        ]
        # Only the structural branches morph. Twigs stay at the freeze pose;
        # at this scale their parent's 2-3 px sway would be invisible anyway,
        # and keeping them static roughly halves the serialized asset.
        morphing = animated and node.depth <= animate_depth
        if morphing:
            chosen = states
            freeze_index = 1
        else:
            freeze_phase = (specs.freeze_phase + offset) % 1.0
            freeze_fraction = branch_fractions(
                node, specs.seed, [freeze_phase], floor=floor,
            )[0]
            freeze_sway, freeze_sway_phase = branch_sway(node, specs.seed, freeze_phase)
            chosen = [fixed_state(
                node, freeze_fraction, SAMPLES,
                sway=freeze_sway, sway_phase=freeze_sway_phase,
            )]
            freeze_index = 0
        ribbon_id = f"{prefix}-b{index}-r"
        vein_id = f"{prefix}-b{index}-v"
        defs.append(morph_definition(
            ribbon_id, tuple(state.ribbon for state in chosen), KEY_TIMES,
            specs.duration, 0.0, animated and morphing, freeze_index=freeze_index,
        ))
        defs.append(morph_definition(
            vein_id, tuple(state.vein for state in chosen), KEY_TIMES,
            specs.duration, 0.0, animated and morphing, freeze_index=freeze_index,
        ))
        major = node.depth <= 1
        opacity = (1.0, .95, .87, .77, .66)[min(4, node.depth)]
        branches.append(_Branch(index, node, ribbon_id, vein_id, opacity, major))
        far.append(use_path(
            ribbon_id, fill=f"url(#{palette}-flesh)", stroke="#7A0C12",
            width=.9, opacity=opacity * .96,
        ))
        far.append(use_path(
            vein_id, stroke=f"url(#{palette}-vein)", width=4.8,
            opacity=.12 * opacity, extra='stroke-linecap="round"',
        ))
        far.append(use_path(
            vein_id, stroke=f"url(#{palette}-vein)",
            width=1.05 if node.depth < 3 else .8,
            opacity=.76 * opacity, extra='stroke-linecap="round"',
        ))
        if node.depth <= 1:
            far.append(use_path(
                vein_id, stroke="#D9DDE3", width=.45, opacity=.22,
                extra='stroke-dasharray="2 12" stroke-linecap="round"',
            ))
    return "".join(defs), "".join(far), branches


def _tendon(prefix: str, anchors, base_width: float, tip_width: float,
            opacity: float = .94, animated: bool = False,
            phase: float = 0.0) -> str:
    """A broad structural tendon that wraps the eye.

    These are deliberately hand-authored: the recursive tree supplies fine
    detail, while three wide bands give the silhouette the organic mass a
    tendril crown alone cannot reach at banner scale.
    """
    spine = catmull_rom(anchors, per_seg=3)
    widths = width_profile(len(spine), base_width, tip_width, 1.55, .22)
    ribbon = compact_ribbon(spine, widths)
    vein = compact_vein(spine)
    parts = [
        path(ribbon, fill=f"url(#{prefix}-flesh)",
             stroke=f"url(#{prefix}-rim)", sw=.7, opacity=opacity),
        path(vein, stroke=f"url(#{prefix}-vein)", sw=max(3.0, base_width * .16),
             opacity=.1, extra='stroke-linecap="round"'),
        path(vein, stroke=f"url(#{prefix}-vein)",
             sw=1.05 if base_width > 28 else .85, opacity=.66,
             extra='stroke-linecap="round"'),
    ]
    dash = (
        f'<path d="{vein}" fill="none" stroke="#D9DDE3" stroke-width=".5" '
        f'opacity=".2" stroke-dasharray="2 13" stroke-linecap="round"'
    )
    if animated:
        parts.append(
            dash + f'><animate attributeName="stroke-dashoffset" '
            f'values="0;-30" dur="5.6s" begin="-{n(phase, 2)}s" '
            'repeatCount="indefinite"/></path>'
        )
    else:
        parts.append(dash + '/>')
    return "".join(parts)


def _background(prefix: str) -> str:
    parts = [rect(0, 0, SPEC.width, SPEC.height, fill=BLACK)]
    parts.append(atmosphere(prefix, SPEC.width, SPEC.height, 1284, 276, 472, .20))
    # A near-invisible technical grid. It keeps the black stage from going flat
    # without reading as a dashboard.
    grid = []
    for x in range(720, SPEC.width, 80):
        grid.append(f"M{x} 76V{SPEC.height - 56}")
    for y in range(116, SPEC.height - 54, 80):
        grid.append(f"M720 {y}H{SPEC.width - 38}")
    parts.append(path("".join(grid), stroke=LINE, sw=.45, opacity=.14))
    parts.append(path(
        "M104 500H402M104 508H236",
        stroke=LINE, sw=.65, opacity=.55,
    ))
    parts.append(line(104, 500, 402, 500, LINE, .65, .55))
    parts.append(circle(1284, 276, 260, fill="none", stroke=SILVER_DIM, sw=.45,
                        opacity=.12, extra='stroke-dasharray="1 23"'))
    return "".join(parts)


def build(animated: bool = True) -> str:
    prefix = PREFIX
    defs = brand_defs(prefix)
    body = [_background(prefix)]

    main = build_tendril_tree(_config())
    upper = build_tendril_tree(_upper_config())
    main_defs, main_uses, main_branches = _build_tree(main, prefix, animated, SPEC, FLOOR)
    upper_defs, upper_uses, upper_branches = _build_tree(
        upper, f"{prefix}-u", animated, SPEC, .34, animate_depth=-1,
        palette_prefix=prefix,
    )
    defs += main_defs + upper_defs
    word_d, _word_w = ARCHIVO.path("SYMBIOTEX", 134, 0, 0, tracking=2.8)
    defs += f'<path id="{prefix}-word" d="{word_d}"/>'
    body.append(f'<g opacity=".52">{upper_uses}</g>')
    body.append(main_uses)

    # Three broad tendons wrap the eye. They are hand-authored because the
    # recursive tree intentionally keeps its twigs thin and diffuse.
    body.append(_tendon(prefix, [
        (1156, 556), (1120, 478), (1112, 388), (1148, 296),
        (1204, 230), (1276, 194), (1348, 186), (1408, 206),
    ], 40.0, 1.6, .95, animated, .8))
    body.append(_tendon(prefix, [
        (1604, 468), (1552, 408), (1502, 344), (1452, 300),
        (1404, 282), (1360, 286),
    ], 31.0, 1.6, .93, animated, 2.1))
    body.append(_tendon(prefix, [
        (1598, 126), (1532, 122), (1468, 140), (1414, 166),
        (1362, 206), (1332, 238),
    ], 25.0, 1.4, .9, animated, 3.4))

    eye_body, _membrane = eye_core(
        prefix, 1284, 276, 1.0, animated=animated,
        freeze_phase=SPEC.freeze_phase, tilt=-7.0,
    )
    body.append(eye_body)

    # Front branches wrap the eye and give the composition depth.
    front = []
    for branch in main_branches:
        if branch.node.depth > 1:
            continue
        front.append(use_path(
            branch.ribbon_id, fill=f"url(#{prefix}-flesh)",
            stroke=f"url(#{prefix}-rim)", width=.5, opacity=.48,
        ))
        front.append(use_path(
            branch.vein_id, stroke=f"url(#{prefix}-vein)", width=.9,
            opacity=.52, extra='stroke-linecap="round"',
        ))
    body.append("".join(front))

    # Threat detail: three fangs hook over the eye.
    fang_rng = stream(prefix + ":fangs", "anchor")
    fangs = []
    for index, (x, y, angle, length) in enumerate((
        (1188, 184, 1.38, 88), (1390, 196, .62, 82), (1418, 374, -.48, 70),
    )):
        anchors = [(x, y)]
        current = angle
        step = length / 4.0
        for _ in range(4):
            current += fang_rng.uniform(-.10, .10)
            nx = anchors[-1][0] + math.cos(current) * step
            ny = anchors[-1][1] + math.sin(current) * step
            anchors.append((nx, ny))
        from scripts.build.geometry import catmull_rom, ribbon_path, width_profile
        spine = catmull_rom(anchors, per_seg=3, closed=False)
        widths = width_profile(len(spine), 11.0 - index * 1.6, .5, 1.7, .22)
        fangs.append(path(ribbon_path(spine, widths), fill=f"url(#{prefix}-flesh)",
                          stroke=f"url(#{prefix}-rim)", sw=.5, opacity=.9))
        fangs.append(path(
            "M" + "L".join(f"{n(px)} {n(py)}" for px, py in spine[::2]),
            stroke=f"url(#{prefix}-vein)", sw=.8, opacity=.6,
            extra='stroke-linecap="round"',
        ))
    body.append("".join(fangs))

    body.append(dust(random.Random(501), SPEC.width, SPEC.height, 54,
                     x_min=700, y_min=24, y_max=544))
    body.append(drift_motes(prefix, random.Random(502), SPEC.width, SPEC.height,
                            8, animated))

    # Typography: the wordmark is outlined; small copy uses the same system
    # monospace stack as the Phase 1 plates. No external font at runtime.
    body.append(f'<use href="#{prefix}-word" fill="#3A0206" opacity=".88" '
                f'transform="translate(103 289)"/>')
    body.append(f'<use href="#{prefix}-word" fill="url(#{prefix}-chrome)" '
                f'transform="translate(100 286)"/>')
    body.append(label(104, 340, "ORGANIC MOTION ENGINE", 14.2, RED,
                      tracking=5.4, opacity=.96))
    body.append(label(104, 386, "THE SYMBIOTE DOES NOT SIMPLY MOVE. IT EVOLVES.",
                      11.4, "#9298A1", tracking=2.7, opacity=.92))
    body.append(path("M104 424H424", stroke=RED, sw=.9, opacity=.62))
    body.append(label(
        104, 446,
        "SEED SX-ORGANIC-BANNER-V1 / FIXED-TOPOLOGY SMIL / NO RUNTIME JS",
        8.1, SILVER_DIM, tracking=2.5, opacity=.62,
    ))
    body.append(corner_hud(
        SPEC.width, SPEC.height,
        "SYMBIOTEX / MOTION SYSTEM 02",
        "ORGANIC BANNER / 6.4S LOOP",
    ))
    # Numerical caption at the lower right.
    body.append(label(
        SPEC.width - 44, SPEC.height - 40,
        f"{main.stats.branches} BRANCHES / {main.stats.points} CONTROL POINTS",
        8.4, SILVER_DIM, anchor="end", tracking=2.4, opacity=.58,
    ))
    ticks = "".join(
        f"M{1490 + i * 9} {SPEC.height - 28}V{SPEC.height - 20 if i % 5 else SPEC.height - 34}"
        for i in range(11)
    )
    body.append(path(ticks, stroke=SILVER_DIM, sw=.55, opacity=.4))
    return scene_doc(SPEC, defs, "".join(body))


def build_animated() -> str:
    return build(True)


def build_still() -> str:
    return build(False)


__all__ = ["SPEC", "build_animated", "build_still", "build"]
