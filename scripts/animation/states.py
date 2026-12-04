"""Fixed-topology organic branch states.

SMIL can only reliably interpolate a path when every keyframe has the same SVG
command sequence. This module resamples every branch to a fixed point count and
collapses the unused tail onto the growth tip. Partial and full states therefore
share a command fingerprint, which lets the compiler emit safe ``d`` morphs.
"""
from __future__ import annotations

import math
from bisect import bisect_right
from dataclasses import dataclass
from typing import Sequence

from scripts.animation.config import Point
from scripts.animation.tendril import TendrilNode
from scripts.build.geometry import (ribbon_polygon, smooth_closed, smooth_open,
                                    width_profile)


@dataclass(frozen=True)
class FixedState:
    ribbon: str
    vein: str
    spine: tuple[Point, ...]
    widths: tuple[float, ...]
    fraction: float


def _cumulative(points: Sequence[Point]) -> tuple[float, ...]:
    values = [0.0]
    for start, end in zip(points, points[1:]):
        values.append(values[-1] + math.dist(start, end))
    return tuple(values)


def compact_ribbon(points: Sequence[Point], widths: Sequence[float]) -> str:
    """A lighter closed ribbon for motion assets.

    One Catmull-Rom sample per polygon edge still produces smooth cubic
    segments, but keeps the serialized ``d`` roughly half the size of the
    diagnostic preview's high-sample ribbon.
    """
    return smooth_closed(ribbon_polygon(points, widths), per_seg=1)


def compact_vein(points: Sequence[Point]) -> str:
    return smooth_open(points, per_seg=2)


def resample_spine(points: Sequence[Point], count: int) -> tuple[Point, ...]:
    """Resample a polyline by arc length with both endpoints preserved."""
    if count < 2:
        raise ValueError("a spine needs at least two samples")
    if len(points) < 2:
        return tuple(points) * count
    cumulative = _cumulative(points)
    total = cumulative[-1]
    if total <= 1e-9:
        return tuple(points[0] for _ in range(count))
    out: list[Point] = []
    segment = 0
    for index in range(count):
        target = total * index / (count - 1)
        while segment < len(cumulative) - 2 and cumulative[segment + 1] < target:
            segment += 1
        span = cumulative[segment + 1] - cumulative[segment]
        if span <= 1e-9:
            out.append(points[segment])
        else:
            local = (target - cumulative[segment]) / span
            a, b = points[segment], points[segment + 1]
            out.append((a[0] + (b[0] - a[0]) * local,
                        a[1] + (b[1] - a[1]) * local))
    return tuple(out)


def _resample_tip(points: Sequence[Point], count: int,
                  fraction: float) -> tuple[Point, ...]:
    """Resample a prefix and pad with the tip to preserve topology."""
    if fraction <= 0.001:
        return tuple(points[0] for _ in range(count))
    visible = max(3, min(count, int(round(count * max(0.0, min(1.0, fraction))))))
    prefix = resample_spine(points, visible)
    if visible >= count:
        return prefix
    return prefix + tuple(prefix[-1] for _ in range(count - visible))


def deform_spine(points: Sequence[Point], amount: float,
                 phase: float) -> tuple[Point, ...]:
    """Displace a spine along its normal by a travelling organic wave.

    The base and tip stay pinned while the middle of the tendril sways. The
    operation preserves the point count and command topology, so the result is
    safe for SMIL ``d`` interpolation.
    """
    if len(points) < 3 or abs(amount) < 1e-9:
        return tuple(points)
    cumulative = _cumulative(points)
    total = cumulative[-1]
    if total <= 1e-9:
        return tuple(points)
    out: list[Point] = []
    for index, point in enumerate(points):
        before = points[max(0, index - 1)]
        after = points[min(len(points) - 1, index + 1)]
        tx, ty = after[0] - before[0], after[1] - before[1]
        length = math.hypot(tx, ty)
        if length <= 1e-9:
            out.append(tuple(point))
            continue
        nx, ny = -ty / length, tx / length
        t = cumulative[index] / total
        envelope = math.sin(math.pi * t)
        wave = math.sin(math.tau * (phase + t * 0.82))
        offset = amount * envelope * wave
        out.append((point[0] + nx * offset, point[1] + ny * offset))
    return tuple(out)


def fixed_state(node: TendrilNode, fraction: float, samples: int = 16,
                sway: float = 0.0, sway_phase: float = 0.0) -> FixedState:
    """Build a fixed-topology ribbon at a growth fraction in ``[0, 1]``."""
    fraction = max(0.0, min(1.0, float(fraction)))
    count = max(4, int(samples))
    spine = _resample_tip(node.spine, count, fraction)
    spine = deform_spine(spine, sway, sway_phase)

    # Widths taper along the visible length. The collapsed tail keeps the tip
    # width so a zero-growth state is a harmless point rather than a hole.
    visible = max(3, min(count, int(round(count * fraction)))) if fraction > 0 else 3
    widths = list(width_profile(visible, node.base_width, node.taper.tip_width,
                                node.taper.bias, node.taper.belly))
    if len(widths) < count:
        widths.extend([widths[-1]] * (count - len(widths)))
    widths = tuple(widths[:count])
    return FixedState(
        ribbon=compact_ribbon(spine, widths),
        vein=compact_vein(spine),
        spine=spine,
        widths=widths,
        fraction=fraction,
    )


def branch_fraction(phase: float, offset: float, depth: int,
                    grow: float = 0.30, hold: float = 0.52,
                    retract: float = 0.18, floor: float = 0.06) -> float:
    """Evaluate a branch's independent grow / hold / retract cycle."""
    from scripts.animation.timeline import growth_envelope

    local = (float(phase) + float(offset)) % 1.0
    value = growth_envelope(local, grow, hold, retract)
    # Deeper branches lag and never quite reach the full envelope, which keeps
    # the silhouette asymmetric instead of producing a synchronized pulse.
    depth_gain = 0.92 ** max(0, depth)
    value *= depth_gain
    if value <= 0.002:
        return 0.0
    return max(value, floor if value > 0.02 else 0.0)


def sampled_states(node: TendrilNode, phases: Sequence[float], offset: float,
                   samples: int, grow: float = 0.30, hold: float = 0.52,
                   retract: float = 0.18) -> tuple[FixedState, ...]:
    return tuple(
        fixed_state(
            node,
            branch_fraction(phase, offset, node.depth, grow, hold, retract),
            samples,
        )
        for phase in phases
    )


def static_state(node: TendrilNode, phase: float, offset: float, samples: int,
                 grow: float = 0.30, hold: float = 0.52,
                 retract: float = 0.18) -> FixedState:
    return fixed_state(
        node,
        branch_fraction(phase, offset, node.depth, grow, hold, retract),
        samples,
    )


def state_lengths(states: Sequence[FixedState]) -> tuple[float, ...]:
    """Diagnostic helper used by tests and manifests."""
    return tuple(
        sum(math.dist(a, b) for a, b in zip(state.spine, state.spine[1:]))
        for state in states
    )
