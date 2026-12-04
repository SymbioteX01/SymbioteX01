"""Deterministic time, easing and growth envelopes.

The animation engine never reads the wall clock. A scene is a pure function of
its configuration, seed and a normalized time value in ``[0, 1)``. This module
contains the small amount of timing maths shared by the SVG compiler, the GIF
exporter and the tests.
"""
from __future__ import annotations

import math
from typing import Callable, Iterable, Sequence


def clamp01(value: float) -> float:
    return 0.0 if value <= 0.0 else 1.0 if value >= 1.0 else float(value)


def smoothstep(value: float) -> float:
    value = clamp01(value)
    return value * value * (3.0 - 2.0 * value)


def smootherstep(value: float) -> float:
    value = clamp01(value)
    return value * value * value * (value * (value * 6.0 - 15.0) + 10.0)


def ease_in_cubic(value: float) -> float:
    return clamp01(value) ** 3


def ease_out_cubic(value: float) -> float:
    value = clamp01(value)
    return 1.0 - (1.0 - value) ** 3


def ease_in_out_cubic(value: float) -> float:
    value = clamp01(value)
    return 4.0 * value ** 3 if value < 0.5 else 1.0 - (-2.0 * value + 2.0) ** 3 / 2.0


def sine_in_out(value: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * clamp01(value))


EASINGS: dict[str, Callable[[float], float]] = {
    "linear": clamp01,
    "smooth": smoothstep,
    "smoother": smootherstep,
    "in": ease_in_cubic,
    "out": ease_out_cubic,
    "in-out": ease_in_out_cubic,
    "sine": sine_in_out,
}

# SMIL's keySplines uses cubic Bezier control points, not arbitrary functions.
EASING_SPLINES: dict[str, str] = {
    "linear": "0 0 1 1",
    "smooth": ".42 0 .58 1",
    "smoother": ".35 0 .25 1",
    "in": ".55 0 1 .45",
    "out": "0 .55 .45 1",
    "in-out": ".65 0 .35 1",
    "sine": ".37 0 .63 1",
}


def ease(value: float, name: str = "smooth") -> float:
    try:
        function = EASINGS[name]
    except KeyError as exc:
        raise ValueError(f"unknown easing: {name}") from exc
    return function(value)


def sample_keyframes(values: Sequence[float], key_times: Sequence[float],
                     time: float) -> float:
    """Linearly sample a keyframe sequence.

    This helper is used for numeric properties and for GIF frame sampling. SVG
    path morphs use SMIL's own interpolation so the browser can run them.
    """
    if len(values) != len(key_times) or len(values) < 2:
        raise ValueError("keyframes need at least two matched values")
    times = [clamp01(value) for value in key_times]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("keyTimes must be strictly increasing")
    time = clamp01(time)
    if time <= times[0]:
        return float(values[0])
    if time >= times[-1]:
        return float(values[-1])
    for index in range(len(times) - 1):
        if times[index] <= time <= times[index + 1]:
            span = times[index + 1] - times[index]
            local = 0.0 if span <= 0 else (time - times[index]) / span
            return float(values[index]) + (float(values[index + 1]) - float(values[index])) * local
    return float(values[-1])


def cycle(time: float, duration: float = 1.0) -> float:
    """Return a normalized phase for a looping timeline."""
    if duration <= 0:
        raise ValueError("duration must be positive")
    return (float(time) / duration) % 1.0


def growth_envelope(phase: float, grow: float = 0.30, hold: float = 0.52,
                    retract: float = 0.18) -> float:
    """A grow / hold / retract envelope in normalized cycle time.

    The three spans must add up to one. The result is zero outside the cycle
    endpoints, one during the hold, and smooth at every boundary.
    """
    if grow <= 0 or hold < 0 or retract <= 0:
        raise ValueError("growth phases must be positive")
    total = grow + hold + retract
    if abs(total - 1.0) > 1e-9:
        raise ValueError("growth phases must add up to one")
    phase = clamp01(phase)
    if phase < grow:
        return smoothstep(phase / grow)
    if phase < grow + hold:
        return 1.0
    return 1.0 - smoothstep((phase - grow - hold) / retract)


def branch_phase(seed: int, label: str, span: float = 0.16) -> float:
    """Stable phase offset derived from an integer seed and branch label."""
    # A tiny local hash avoids importing the animation RNG and keeps this
    # module usable by tests without constructing a tree.
    payload = f"{seed}:{label}".encode("utf-8")
    value = 2166136261
    for byte in payload:
        value ^= byte
        value = (value * 16777619) & 0xFFFFFFFF
    return ((value / 0xFFFFFFFF) * span) % 1.0


def loop_time(time: float, duration: float) -> float:
    """Wrap a scene time into ``[0, duration)``."""
    return float(time) % duration


def sequence_duration(times: Iterable[float], fps: float) -> float:
    """Return the exact duration of a fixed-fps frame sequence."""
    if fps <= 0:
        raise ValueError("fps must be positive")
    return len(tuple(times)) / fps
