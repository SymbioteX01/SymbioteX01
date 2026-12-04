"""Compatible SVG path interpolation and SMIL path-morph compilation.

The engine only morphs paths that have an identical command sequence and
identical coordinate arity. Incompatible geometry is never coerced into a
broken ``d`` animation; callers can fall back to a crossfade or a static pose.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Iterable, Sequence

from scripts.build.svgkit import n
from scripts.animation.timeline import EASING_SPLINES


class PathMorphError(ValueError):
    """Raised when two paths cannot be interpolated safely."""


_COMMAND_RE = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)")
_NUMBER_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_ARITY = {
    "M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4,
    "Q": 4, "T": 2, "A": 7, "Z": 0,
}
_MORPHABLE = set("MLCQSTZ")
_RELATIVE = set("mlhvcsqtaz")


@dataclass(frozen=True)
class PathCommand:
    command: str
    values: tuple[float, ...]


def _as_number(raw: str) -> float:
    value = float(raw)
    if not math.isfinite(value):
        raise PathMorphError("path contains a non-finite number")
    return value


def parse_path(d: str) -> tuple[PathCommand, ...]:
    """Parse an absolute SVG path into a command sequence.

    Relative commands and arcs are rejected for morphing. They are valid SVG,
    but relative deltas and arc flags do not interpolate reliably as a simple
    command-structure contract. The engine generates absolute M/C/Z paths, so
    rejecting them is a safety property rather than a limitation for scenes.
    """
    if not isinstance(d, str) or not d.strip():
        raise PathMorphError("empty path")
    text = d.strip()
    if not text or text[0] not in "Mm":
        raise PathMorphError("path must start with moveto")
    if any(char in _RELATIVE for char in text):
        raise PathMorphError("relative path commands are not morphable")
    commands: list[PathCommand] = []
    position = 0
    for match in _COMMAND_RE.finditer(text):
        if text[position:match.start()].strip(" ,\t\r\n"):
            raise PathMorphError("unexpected characters between path commands")
        command = match.group(1)
        if command not in _MORPHABLE:
            raise PathMorphError(f"unsupported morph command: {command}")
        numbers = [_as_number(raw) for raw in _NUMBER_RE.findall(match.group(2))]
        if command == "Z":
            if numbers:
                raise PathMorphError("closepath carries coordinates")
        else:
            arity = _ARITY[command]
            if not numbers or len(numbers) % arity:
                raise PathMorphError(f"wrong coordinate count for {command}")
            if len(numbers) != arity:
                raise PathMorphError(
                    "implicit repeated commands are not supported for morphing"
                )
        commands.append(PathCommand(command, tuple(numbers)))
        position = match.end()
    if text[position:].strip(" ,\t\r\n"):
        raise PathMorphError("trailing characters in path")
    if not commands:
        raise PathMorphError("path has no commands")
    return tuple(commands)


def path_signature(d: str) -> tuple[tuple[str, int], ...]:
    """A stable topology fingerprint for compatibility checks."""
    return tuple((command.command, len(command.values)) for command in parse_path(d))


def compatible(first: str, second: str) -> bool:
    try:
        return path_signature(first) == path_signature(second)
    except PathMorphError:
        return False


def require_compatible(paths: Sequence[str]) -> None:
    if len(paths) < 2:
        return
    signature = path_signature(paths[0])
    for index, path in enumerate(paths[1:], start=1):
        if path_signature(path) != signature:
            raise PathMorphError(f"path {index} has a different command topology")


def interpolate(first: str, second: str, t: float) -> str:
    """Interpolate two compatible absolute paths at normalized time ``t``."""
    a = parse_path(first)
    b = parse_path(second)
    if len(a) != len(b) or any(
        (left.command, len(left.values)) != (right.command, len(right.values))
        for left, right in zip(a, b)
    ):
        raise PathMorphError("path command topologies do not match")
    t = max(0.0, min(1.0, float(t)))
    out: list[str] = []
    for left, right in zip(a, b):
        if left.command == "Z":
            out.append("Z")
            continue
        values = [
            left_value + (right_value - left_value) * t
            for left_value, right_value in zip(left.values, right.values)
        ]
        out.append(left.command + " ".join(n(value, 2) for value in values))
    return "".join(out)


def interpolate_sequence(paths: Sequence[str], times: Sequence[float],
                         time: float) -> str:
    """Sample a compatible path sequence at a normalized time."""
    if len(paths) != len(times) or len(paths) < 2:
        raise PathMorphError("paths and times must be matched sequences")
    require_compatible(paths)
    time = max(0.0, min(1.0, float(time)))
    if time <= times[0]:
        return paths[0]
    if time >= times[-1]:
        return paths[-1]
    for index in range(len(times) - 1):
        if times[index] <= time <= times[index + 1]:
            span = times[index + 1] - times[index]
            local = 0.0 if span <= 0 else (time - times[index]) / span
            if local <= 0.0:
                return paths[index]
            if local >= 1.0:
                return paths[index + 1]
            return interpolate(paths[index], paths[index + 1], local)
    return paths[-1]


def morph_animation(values: Sequence[str], duration: float,
                    key_times: Sequence[float] | None = None,
                    easing: str = "smooth", begin: float = 0.0,
                    attribute: str = "d") -> str:
    """Emit a safe SMIL ``d`` animation for a compatible path sequence."""
    if len(values) < 2:
        raise PathMorphError("a morph needs at least two path states")
    require_compatible(values)
    if key_times is None:
        key_times = [index / (len(values) - 1) for index in range(len(values))]
    if len(key_times) != len(values):
        raise PathMorphError("keyTimes must match the path sequence")
    if any(not 0.0 <= float(value) <= 1.0 for value in key_times):
        raise PathMorphError("keyTimes must be inside 0..1")
    if any(b <= a for a, b in zip(key_times, key_times[1:])):
        raise PathMorphError("keyTimes must be strictly increasing")
    spline = EASING_SPLINES.get(easing)
    if spline is None:
        raise PathMorphError(f"unknown easing: {easing}")
    splines = ";".join([spline] * (len(values) - 1))
    times = ";".join(n(value, 4) for value in key_times)
    path_values = ";".join(values)
    return (
        f'<animate attributeName="{attribute}" values="{path_values}" '
        f'keyTimes="{times}" calcMode="spline" keySplines="{splines}" '
        f'dur="{n(duration)}s" begin="{n(begin)}s" repeatCount="indefinite"/>'
    )


def safe_morph_animation(values: Iterable[str], duration: float,
                         key_times: Sequence[float] | None = None,
                         easing: str = "smooth", begin: float = 0.0) -> str | None:
    """Return a morph animation, or ``None`` if the topology is incompatible."""
    try:
        return morph_animation(tuple(values), duration, key_times, easing, begin)
    except PathMorphError:
        return None
