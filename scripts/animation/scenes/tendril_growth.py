"""Tendril growth study: an organism unfurls, holds, and retracts."""
from __future__ import annotations

import math
from dataclasses import dataclass

from scripts.animation.config import Bounds, TendrilConfig
from scripts.animation.scenes.common import (SceneSpec, atmosphere,
                                             branch_offset, brand_defs,
                                             corner_hud, dust, drift_motes,
                                             micro_text, scene_doc, text_outline)
from scripts.animation.states import fixed_state
from scripts.animation.tendril import build_tendril_tree
from scripts.build.palette import (BLACK, BLOOD, DEEP, HOT, LINE, RED, SILVER,
                                   SILVER_BRIGHT, SILVER_DIM, WHITE)
from scripts.build.svgkit import (circle, label, line, n, path, rect)
from scripts.build.typography import ARCHIVO

SPEC = SceneSpec(
    key="tendril-growth",
    width=1000,
    height=600,
    title="SYMBIOTEX tendril growth study",
    description=(
        "A procedural black tendril unfurls from a crimson root, holds its "
        "grown silhouette, then retracts into the dark on a black stage."
    ),
    duration=7.2,
    fps=12.5,
    gif_width=800,
    seed="SX-TENDRIL-GROWTH-V1",
    freeze_phase=.5,
)

PREFIX = "tg"
SAMPLES = 9
FREEZE_PHASE = .5
# A branch's local timeline: appear, hold through the frozen pose, release.
KEY_TIMES = (0.0, .12, .28, .50, .58, .88, 1.0)
FRACTIONS = (0.0, 0.0, 1.0, 1.0, 1.0, 0.0, 0.0)


def _config() -> TendrilConfig:
    return TendrilConfig(
        root_seed=SPEC.seed,
        bounds=Bounds(SPEC.width, SPEC.height, 34),
        origin=(620.0, 540.0),
        base_angle=math.radians(-90.0),
        depth=3,
        children_min=2,
        children_max=2,
        length_min=190.0,
        length_max=270.0,
        base_width=36.0,
        tip_width=.7,
        taper_bias=1.55,
        belly=.28,
        curl=.65,
        wobble=.12,
        branch_angle_min=.30,
        branch_angle_max=.95,
        length_decay_min=.72,
        length_decay_max=.88,
        width_decay_min=.78,
        width_decay_max=.90,
        segments=5,
        samples_per_segment=6,
        growth_duration=.50,
        growth_decay=.87,
        growth_jitter=.03,
        max_branches=24,
        max_points=9000,
        max_attempts=34,
        min_branch_length=13.0,
        min_branch_width=.7,
        safe_margin=5.0,
    )


def _branch_states(node, seed: str, times) -> list:
    """Seven fixed-topology states with an exact frozen keyframe at 3.6 s."""
    offset = branch_offset(seed, node)
    states = []
    for phase, fraction in zip(times, FRACTIONS):
        # Sway is sampled independently for each key, but the frozen key uses
        # the scene's freeze phase so the still and animated frame agree.
        sway_phase = (phase + offset) % 1.0
        sway = (0.035 * node.base_width + .35) if fraction > 0 else 0.0
        states.append(fixed_state(
            node, fraction, SAMPLES, sway=sway, sway_phase=sway_phase,
        ))
    return states


def build(animated: bool = True) -> str:
    prefix = PREFIX
    defs = brand_defs(prefix)
    tree = build_tendril_tree(_config())
    body = [rect(0, 0, SPEC.width, SPEC.height, fill=BLACK)]
    body.append(atmosphere(prefix, SPEC.width, SPEC.height, 656, 330, 360, .18))

    # Specimen geometry: a thin circular stage, crosshair and measuring rule.
    stage = [
        circle(690, 326, 246, fill="none", stroke=LINE, sw=.55, opacity=.45),
        circle(690, 326, 246, fill="none", stroke=SILVER_DIM, sw=.45,
                opacity=.14, extra='stroke-dasharray="1 19"'),
        circle(690, 326, 192, fill="none", stroke=RED, sw=.45, opacity=.1,
                extra='stroke-dasharray="4 14"'),
        path(
            "M444 326H936M690 82V550",
            stroke=LINE, sw=.45, opacity=.28,
            extra='stroke-dasharray="2 10"',
        ),
        circle(690, 326, 2.2, fill=RED, opacity=.5),
    ]
    body.append("".join(stage))

    # Ground haze and root scar.
    body.append(path("M430 552H884", stroke=LINE, sw=.7, opacity=.5))
    body.append(path("M478 552H560M770 552H844", stroke=RED, sw=.8, opacity=.36))
    body.append(circle(620, 540, 48, fill=f"url(#{prefix}-bloom)", opacity=.36))

    defs_list: list[str] = []
    uses: list[str] = []
    for index, node in enumerate(tree.nodes()):
        offset = branch_offset(SPEC.seed, node)
        delay = .04 + .08 * offset
        times = [0.0, delay, .28, .50, .58, .88, 1.0]
        states = _branch_states(node, SPEC.seed, times)
        ribbon_id = f"{prefix}-b{index}-r"
        vein_id = f"{prefix}-b{index}-v"
        freeze_index = 3  # times[3] == 0.50, the exact freeze pose
        morphing = node.depth <= 2
        if animated and morphing:
            from scripts.animation.morph import morph_animation
            ribbon_values = [state.ribbon for state in states]
            vein_values = [state.vein for state in states]
            defs_list.append(
                f'<path id="{ribbon_id}" d="{ribbon_values[0]}">'
                + morph_animation(ribbon_values, SPEC.duration,
                                  key_times=times, easing="smooth")
                + '</path>'
            )
            defs_list.append(
                f'<path id="{vein_id}" d="{vein_values[0]}">'
                + morph_animation(vein_values, SPEC.duration,
                                  key_times=times, easing="smooth")
                + '</path>'
            )
        else:
            frozen = states[freeze_index]
            defs_list.append(f'<path id="{ribbon_id}" d="{frozen.ribbon}"/>')
            defs_list.append(f'<path id="{vein_id}" d="{frozen.vein}"/>')

        opacity = (1.0, .95, .87, .76, .62)[min(4, node.depth)]
        branch_markup = (
            f'<use href="#{ribbon_id}" fill="url(#{prefix}-flesh)" '
            f'stroke="#7A0C12" stroke-width=".9" '
            f'opacity="{n(opacity * .94)}"/>'
            f'<use href="#{vein_id}" fill="none" stroke="url(#{prefix}-vein)" '
            f'stroke-width="{n(4.6 if node.depth < 2 else 3.4)}" '
            f'opacity="{n(.14 * opacity)}" stroke-linecap="round"/>'
            f'<use href="#{vein_id}" fill="none" stroke="url(#{prefix}-vein)" '
            f'stroke-width="{n(1.2 if node.depth < 3 else .9)}" '
            f'opacity="{n(.8 * opacity)}" stroke-linecap="round"/>'
        )
        if node.depth == 0:
            branch_markup += (
                f'<use href="#{vein_id}" fill="none" stroke="#D9DDE3" '
                f'stroke-width=".45" opacity=".2" '
                'stroke-dasharray="2 13" stroke-linecap="round"/>'
            )
        if animated and not morphing:
            # Twigs keep their frozen geometry and fade in as a group. A full
            # path morph for every depth-4 twig would quadruple the asset for
            # movement that is only a few pixels at this scale.
            fade = (
                f'<g opacity="0"><animate attributeName="opacity" '
                f'values="0;0;1;1;0;0" '
                f'keyTimes="0;{n(delay, 4)};.30;.78;.92;1" dur="7.2s" '
                'repeatCount="indefinite"/>'
                + branch_markup + '</g>'
            )
            uses.append(fade)
        else:
            uses.append(branch_markup)
    defs += "".join(defs_list)
    body.append("".join(uses))

    body.append(dust(__import__("random").Random(811), SPEC.width, SPEC.height,
                     42, x_min=390, y_min=54, y_max=566))
    body.append(drift_motes(prefix, __import__("random").Random(812),
                            SPEC.width, SPEC.height, 6, animated))

    # Typography: two outlined display lines and monospace support copy.
    body.append(label(56, 76, "MOTION STUDY / 02", 9.4, RED, tracking=4.0,
                      opacity=.9))
    body.append(label(56, 100, "PROCEDURAL ORGANISM / GROWTH CYCLE", 8.6,
                      SILVER_DIM, tracking=2.6, opacity=.7))
    body.append(path("M56 118H214", stroke=LINE, sw=.7, opacity=.6))
    t1, _ = text_outline("TENDRIL", 72, 54, 208, "url(#%s-chrome)" % prefix,
                         tracking=1.0)
    t2, _ = text_outline("GROWTH", 72, 54, 284, "url(#%s-chrome)" % prefix,
                         tracking=1.0)
    body.append(t1 + t2)
    body.append(label(56, 330, "FIXED-TOPOLOGY MORPH / 7.2 S LOOP", 8.8,
                      SILVER_DIM, tracking=2.4, opacity=.7))
    body.append(label(56, 360, "THE ORGANISM UNFURLS, HOLDS ITS", 9.4,
                      "#9298A1", tracking=2.2, opacity=.82))
    body.append(label(56, 378, "SILHOUETTE, THEN RETRACTS INTO", 9.4,
                      "#9298A1", tracking=2.2, opacity=.82))
    body.append(label(56, 396, "THE DARK. NO RUNTIME JAVASCRIPT.", 9.4,
                      "#9298A1", tracking=2.2, opacity=.82))
    body.append(path("M56 424H284", stroke=RED, sw=.8, opacity=.55))

    # Growth timeline with an animated playhead.
    body.append(label(56, 456, "GROW", 8.0, SILVER_DIM, tracking=2.4, opacity=.7))
    body.append(label(148, 456, "HOLD", 8.0, SILVER_DIM, tracking=2.4, opacity=.7))
    body.append(label(240, 456, "RELEASE", 8.0, SILVER_DIM, tracking=2.4, opacity=.7))
    body.append(path("M56 470H284", stroke=LINE, sw=1.0, opacity=.8))
    body.append(path("M56 470H142", stroke=RED, sw=1.0, opacity=.72))
    body.append(path("M142 470H238", stroke=SILVER_DIM, sw=1.0, opacity=.55))
    body.append(path("M238 470H284", stroke=LINE, sw=1.0, opacity=.9))
    body.append(path("M56 466V474M142 466V474M238 466V474", stroke=SILVER_DIM,
                     sw=.7, opacity=.6))
    if animated:
        body.append(
            '<circle cx="56" cy="470" r="2.6" fill="#FFFFFF" opacity=".9">'
            '<animate attributeName="cx" values="56;284;284" '
            'keyTimes="0;.86;1" dur="7.2s" repeatCount="indefinite"/>'
            '</circle>'
        )
    else:
        body.append(circle(160, 470, 2.6, fill=WHITE, opacity=.9))

    body.append(label(56, 520, f"SEED {SPEC.seed}", 8.2, SILVER_DIM,
                      tracking=2.2, opacity=.62))
    body.append(label(56, 538, f"{tree.stats.branches} BRANCHES / "
                      f"{tree.stats.points} CONTROL POINTS", 8.2, SILVER_DIM,
                      tracking=2.2, opacity=.62))
    body.append(corner_hud(SPEC.width, SPEC.height,
                           "SYMBIOTEX / MOTION SYSTEM 02",
                           "TENDRIL GROWTH / 7.2S LOOP"))
    # Right-side ruler ticks.
    ticks = "".join(
        f"M952 {96 + i * 15}H{960 if i % 5 else 968}" for i in range(30)
    )
    body.append(path(ticks, stroke=LINE, sw=.55, opacity=.5))
    body.append(label(978, 544, "02B", 9.0, SILVER_DIM, tracking=2.0,
                      anchor="end", opacity=.6))
    return scene_doc(SPEC, defs, "".join(body))


def build_animated() -> str:
    return build(True)


def build_still() -> str:
    return build(False)


__all__ = ["SPEC", "build", "build_animated", "build_still"]
