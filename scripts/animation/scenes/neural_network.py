"""Neural field study: a deterministic graph fires crimson pulses."""
from __future__ import annotations

import math

from scripts.animation.config import KeepOut
from scripts.animation.neural import (NeuralConfig, build_neural_graph,
                                      point_along_edge)
from scripts.animation.scenes.common import (SceneSpec, atmosphere,
                                             brand_defs, corner_hud, dust,
                                             drift_motes, scene_doc,
                                             stable_phase, text_outline)
from scripts.build.palette import (BLACK, BLOOD, DEEP, HOT, LINE, RED, SILVER,
                                   SILVER_BRIGHT, SILVER_DIM, WHITE)
from scripts.build.svgkit import (circle, label, line, n, path, rect)
from scripts.build.typography import ARCHIVO

SPEC = SceneSpec(
    key="neural-network",
    width=1200,
    height=620,
    title="SYMBIOTEX neural field",
    description=(
        "A deterministic neural graph of silver synapses and crimson signal "
        "pulses drifts over a black stage beside the word neural field."
    ),
    duration=7.2,
    fps=12.5,
    gif_width=800,
    seed="SX-NEURAL-FIELD-V1",
    freeze_phase=.5,
)

PREFIX = "nf"
PULSE_DURATION = 3.6  # exactly half the scene loop, so pulses wrap cleanly


def _config() -> NeuralConfig:
    return NeuralConfig(
        root_seed=SPEC.seed,
        width=SPEC.width,
        height=SPEC.height,
        margin=46.0,
        node_count=46,
        edge_limit=68,
        max_degree=4,
        min_distance=47.0,
        cluster_count=5,
        cluster_spread=104.0,
        long_edges=6,
        pulse_count=14,
        pulse_width=1.7,
        keep_out=(KeepOut.rect(30, 398, 432, 198, 18),),
    )


def build(animated: bool = True) -> str:
    prefix = PREFIX
    graph = build_neural_graph(_config())
    defs = brand_defs(prefix, chrome=True)
    defs += (
        f'<radialGradient id="{prefix}-node" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="#FFFFFF"/><stop offset=".35" stop-color="{SILVER}"/>'
        f'<stop offset="1" stop-color="{SILVER_DIM}"/></radialGradient>'
        f'<radialGradient id="{prefix}-flash" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="#FFF4EF" stop-opacity=".95"/>'
        f'<stop offset=".25" stop-color="{HOT}" stop-opacity=".7"/>'
        f'<stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>'
    )
    body = [rect(0, 0, SPEC.width, SPEC.height, fill=BLACK)]
    body.append(atmosphere(prefix, SPEC.width, SPEC.height, 760, 300, 430, .14))

    # Technical substrate behind the graph.
    grid = []
    for x in range(150, SPEC.width - 30, 100):
        grid.append(f"M{x} 70V{SPEC.height - 48}")
    for y in range(110, SPEC.height - 40, 100):
        grid.append(f"M120 {y}H{SPEC.width - 34}")
    body.append(path("".join(grid), stroke=LINE, sw=.45, opacity=.17))
    body.append(circle(766, 298, 246, fill="none", stroke=LINE, sw=.55,
                       opacity=.36))
    body.append(circle(766, 298, 246, fill="none", stroke=SILVER_DIM, sw=.45,
                       opacity=.12, extra='stroke-dasharray="1 21"'))
    body.append(path("M520 298H1012M766 52V544", stroke=LINE, sw=.45,
                     opacity=.2, extra='stroke-dasharray="2 12"'))

    # Synapses. Two passes: a faint wide halo and a fine silver line.
    edges: list[str] = []
    for edge in graph.edges:
        edges.append(
            f'<path d="{edge.path}" fill="none" stroke="{SILVER_DIM}" '
            f'stroke-width="{n(2.6 if edge.pulse else 2.0)}" '
            f'opacity="{n(.08 if edge.pulse else .055)}" stroke-linecap="round"/>'
        )
        edges.append(
            f'<path d="{edge.path}" fill="none" stroke="{SILVER}" '
            f'stroke-width="{n(.95 if edge.pulse else .7)}" '
            f'opacity="{n(.42 if edge.pulse else .26)}" stroke-linecap="round"/>'
        )
    body.append("".join(edges))

    # Nodes: hubs get a halo, a bright core and a slow breath.
    nodes: list[str] = []
    for node in graph.nodes:
        radius = node.radius
        fill = f"url(#{prefix}-node)" if not node.is_hub else WHITE
        nodes.append(
            f'<circle cx="{n(node.x)}" cy="{n(node.y)}" r="{n(radius)}" '
            f'fill="{fill}" opacity="{n(.35 + .5 * node.intensity)}"/>'
        )
        if node.is_hub:
            nodes.append(
                f'<circle cx="{n(node.x)}" cy="{n(node.y)}" r="{n(radius * 4.4)}" '
                f'fill="url(#{prefix}-flash)" opacity=".2"/>'
            )
            nodes.append(
                f'<circle cx="{n(node.x)}" cy="{n(node.y)}" r="{n(radius + 1.8)}" '
                f'fill="none" stroke="{RED}" stroke-width=".6" opacity=".4"/>'
            )
        if animated and node.degree >= 3:
            peak = min(1.0, .5 + .45 * node.intensity)
            base = .3 + .45 * node.intensity
            nodes.append(
                f'<circle cx="{n(node.x)}" cy="{n(node.y)}" r="{n(radius * 2.1)}" '
                f'fill="{RED}" opacity="{n(base)}">'
                f'<animate attributeName="opacity" values="{n(base)};{n(peak)};{n(base)}" '
                f'dur="7.2s" begin="-{n(node.phase * 7.2, 2)}s" '
                'repeatCount="indefinite"/></circle>'
            )
    body.append("".join(nodes))

    # Signal pulses. The static frame samples each pulse at the same phase the
    # SMIL clock would show at 3.6 s.
    pulses: list[str] = []
    for edge in graph.edges:
        if not edge.pulse:
            continue
        phase = stable_phase(SPEC.seed, f"pulse:{edge.index}")
        if animated:
            pulses.append(
                f'<circle r="{n(edge.pulse_radius + .4)}" fill="{RED}" '
                f'opacity=".95" filter="url(#{prefix}-redglow)">'
                f'<animateMotion dur="{n(PULSE_DURATION, 1)}s" '
                f'begin="-{n(phase * PULSE_DURATION, 3)}s" '
                f'repeatCount="indefinite" path="{edge.path}"/></circle>'
            )
        else:
            x, y = point_along_edge(edge, phase)
            pulses.append(
                f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(edge.pulse_radius + .3)}" '
                f'fill="{RED}" opacity=".95" filter="url(#{prefix}-redglow)"/>'
            )
    body.append("".join(pulses))

    body.append(dust(__import__("random").Random(901), SPEC.width, SPEC.height,
                     48, x_min=70, y_min=40, y_max=580))
    body.append(drift_motes(prefix, __import__("random").Random(902),
                            SPEC.width, SPEC.height, 8, animated))

    # Bottom-left title block. The graph keep-out protects this rectangle.
    body.append(label(56, 424, "SIGNAL / TISSUE / 46 NODES", 8.6, RED,
                      tracking=3.4, opacity=.82))
    t1, _ = text_outline("NEURAL", 66, 54, 490, "url(#%s-chrome)" % prefix,
                         tracking=1.0)
    t2, _ = text_outline("FIELD", 66, 54, 556, "url(#%s-chrome)" % prefix,
                         tracking=1.0)
    body.append(t1 + t2)
    body.append(label(56, 584, "DETERMINISTIC GRAPH / PACED SIGNAL / 7.2 S LOOP",
                      8.4, SILVER_DIM, tracking=2.3, opacity=.65))
    body.append(corner_hud(SPEC.width, SPEC.height,
                           "SYMBIOTEX / MOTION SYSTEM 02",
                           "NEURAL FIELD / 7.2S LOOP"))

    # Reading key at bottom right.
    body.append(label(SPEC.width - 46, SPEC.height - 42,
                      f"{graph.stats['nodes']} NODES / {graph.stats['edges']} SYNAPSES / "
                      f"{graph.stats['pulses']} PULSES", 8.4, SILVER_DIM,
                      anchor="end", tracking=2.3, opacity=.62))
    ticks = "".join(
        f"M{SPEC.width - 42} {350 + i * 11}H{SPEC.width - 34 if i % 5 else SPEC.width - 28}"
        for i in range(17)
    )
    body.append(path(ticks, stroke=LINE, sw=.55, opacity=.5))
    return scene_doc(SPEC, defs, "".join(body))


def build_animated() -> str:
    return build(True)


def build_still() -> str:
    return build(False)


__all__ = ["SPEC", "build", "build_animated", "build_still"]
