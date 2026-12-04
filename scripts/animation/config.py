"""Configuration, bounds and keep-out contracts for the tendril engine."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Literal

Point = tuple[float, float]


def _finite(*values: float) -> bool:
    return all(math.isfinite(float(value)) for value in values)


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


@dataclass(frozen=True)
class Bounds:
    """A finite rendering rectangle with an inset safety padding."""

    width: float
    height: float
    padding: float = 24.0

    def __post_init__(self) -> None:
        if not _finite(self.width, self.height, self.padding):
            raise ValueError("bounds values must be finite")
        if self.width <= 0 or self.height <= 0:
            raise ValueError("bounds width and height must be positive")
        if self.padding < 0:
            raise ValueError("bounds padding cannot be negative")
        if self.padding * 2 >= min(self.width, self.height):
            raise ValueError("bounds padding leaves no drawable area")

    @property
    def min_x(self) -> float:
        return self.padding

    @property
    def min_y(self) -> float:
        return self.padding

    @property
    def max_x(self) -> float:
        return self.width - self.padding

    @property
    def max_y(self) -> float:
        return self.height - self.padding

    def contains(self, point: Point, margin: float = 0.0) -> bool:
        if not _finite(*point):
            return False
        margin = max(0.0, float(margin))
        return (
            self.min_x + margin <= point[0] <= self.max_x - margin
            and self.min_y + margin <= point[1] <= self.max_y - margin
        )

    def clamp(self, point: Point, margin: float = 0.0) -> Point:
        margin = max(0.0, float(margin))
        low_x, high_x = self.min_x + margin, self.max_x - margin
        low_y, high_y = self.min_y + margin, self.max_y - margin
        if low_x > high_x:
            low_x = high_x = (self.min_x + self.max_x) / 2
        if low_y > high_y:
            low_y = high_y = (self.min_y + self.max_y) / 2
        return (
            _clamp(float(point[0]), low_x, high_x),
            _clamp(float(point[1]), low_y, high_y),
        )


def _point_segment_distance(point: Point, start: Point, end: Point) -> float:
    px, py = point
    ax, ay = start
    bx, by = end
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = _clamp(t, 0.0, 1.0)
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _segment_rect_intersects(start: Point, end: Point, rect: tuple[float, float, float, float]) -> bool:
    """Liang-Barsky segment/rectangle test, including contained segments."""
    x0, y0, x1, y1 = rect
    ax, ay = start
    bx, by = end
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0

    for p, q in (
        (-dx, ax - x0),
        (dx, x1 - ax),
        (-dy, ay - y0),
        (dy, y1 - ay),
    ):
        if p == 0:
            if q < 0:
                return False
        else:
            ratio = q / p
            if p < 0:
                t0 = max(t0, ratio)
            else:
                t1 = min(t1, ratio)
            if t0 > t1:
                return False
    return True


@dataclass(frozen=True)
class KeepOut:
    """A circular or rectangular zone the organism must not enter."""

    kind: Literal["circle", "rect"]
    x: float
    y: float
    w: float = 0.0
    h: float = 0.0
    r: float = 0.0
    margin: float = 0.0

    def __post_init__(self) -> None:
        if self.kind not in ("circle", "rect"):
            raise ValueError("keep-out kind must be 'circle' or 'rect'")
        if not _finite(self.x, self.y, self.w, self.h, self.r, self.margin):
            raise ValueError("keep-out values must be finite")
        if self.margin < 0:
            raise ValueError("keep-out margin cannot be negative")
        if self.kind == "circle":
            if self.r <= 0:
                raise ValueError("circle keep-out radius must be positive")
        else:
            if self.w <= 0 or self.h <= 0:
                raise ValueError("rect keep-out width and height must be positive")

    @classmethod
    def circle(cls, cx: float, cy: float, radius: float, margin: float = 0.0) -> "KeepOut":
        return cls(kind="circle", x=cx, y=cy, r=radius, margin=margin)

    @classmethod
    def rect(cls, x: float, y: float, width: float, height: float,
             margin: float = 0.0) -> "KeepOut":
        return cls(kind="rect", x=x, y=y, w=width, h=height, margin=margin)

    def contains(self, point: Point, extra_margin: float = 0.0) -> bool:
        if not _finite(*point):
            return False
        margin = self.margin + max(0.0, float(extra_margin))
        if self.kind == "circle":
            return math.hypot(point[0] - self.x, point[1] - self.y) <= self.r + margin
        return (
            self.x - margin <= point[0] <= self.x + self.w + margin
            and self.y - margin <= point[1] <= self.y + self.h + margin
        )

    def intersects_segment(self, start: Point, end: Point,
                           extra_margin: float = 0.0) -> bool:
        if not _finite(*start, *end):
            return True
        margin = self.margin + max(0.0, float(extra_margin))
        if self.kind == "circle":
            return _point_segment_distance((self.x, self.y), start, end) <= self.r + margin
        return _segment_rect_intersects(
            start,
            end,
            (self.x - margin, self.y - margin,
             self.x + self.w + margin, self.y + self.h + margin),
        )


@dataclass(frozen=True)
class Taper:
    """Immutable taper parameters shared by every branch in one tree."""

    tip_width: float
    bias: float
    belly: float

    def __post_init__(self) -> None:
        if not _finite(self.tip_width, self.bias, self.belly):
            raise ValueError("taper values must be finite")
        if self.tip_width <= 0:
            raise ValueError("taper tip width must be positive")
        if self.bias <= 0:
            raise ValueError("taper bias must be positive")
        if self.belly < 0:
            raise ValueError("taper belly cannot be negative")


@dataclass(frozen=True)
class TendrilConfig:
    """Complete contract for one deterministic tendril tree."""

    root_seed: str = "SX-ORGANIC-TENDRIL-V1"
    bounds: Bounds = field(default_factory=lambda: Bounds(1200, 675, 28))
    origin: Point = (900.0, 560.0)
    base_angle: float = math.radians(205.0)

    depth: int = 3
    children_min: int = 1
    children_max: int = 3
    length_min: float = 82.0
    length_max: float = 138.0
    base_width: float = 24.0
    tip_width: float = 0.75
    taper_bias: float = 1.7
    belly: float = 0.18

    curl: float = 0.72
    wobble: float = 0.16
    branch_angle_min: float = 0.32
    branch_angle_max: float = 1.05
    length_decay_min: float = 0.58
    length_decay_max: float = 0.80
    width_decay_min: float = 0.45
    width_decay_max: float = 0.68

    segments: int = 5
    samples_per_segment: int = 8
    growth_duration: float = 0.55
    growth_decay: float = 0.88
    growth_jitter: float = 0.035

    max_branches: int = 40
    max_points: int = 4000
    max_attempts: int = 20
    min_branch_length: float = 16.0
    min_branch_width: float = 0.9
    safe_margin: float = 6.0
    keep_out: tuple[KeepOut, ...] = ()

    @property
    def taper(self) -> Taper:
        """The taper contract used by full and partial branch states."""
        return Taper(self.tip_width, self.taper_bias, self.belly)

    def __post_init__(self) -> None:
        object.__setattr__(self, "keep_out", tuple(self.keep_out))
        if not self.root_seed:
            raise ValueError("root_seed cannot be empty")
        if not _finite(self.origin[0], self.origin[1], self.base_angle):
            raise ValueError("origin and base angle must be finite")
        if not self.bounds.contains(self.origin, self.safe_margin):
            raise ValueError("origin must sit inside bounds with safe_margin")

        if not 0 <= self.depth <= 5:
            raise ValueError("depth must be between 0 and 5")
        if not 0 <= self.children_min <= self.children_max <= 4:
            raise ValueError("children must satisfy 0 <= min <= max <= 4")
        if self.depth == 0 and self.children_max:
            # A zero-depth tree is a single tendril. This is valid, but make the
            # intent explicit rather than silently ignoring child settings.
            pass

        if not _finite(self.length_min, self.length_max):
            raise ValueError("branch lengths must be finite")
        if self.length_min <= 0 or self.length_min > self.length_max:
            raise ValueError("branch lengths must satisfy 0 < min <= max")
        if not _finite(self.base_width, self.tip_width):
            raise ValueError("widths must be finite")
        if self.base_width <= 0 or not 0 < self.tip_width < self.base_width:
            raise ValueError("widths must satisfy 0 < tip < base")
        if not _finite(self.taper_bias, self.belly) or self.taper_bias <= 0 or self.belly < 0:
            raise ValueError("taper bias must be positive and belly non-negative")

        if not _finite(self.curl, self.wobble):
            raise ValueError("curvature values must be finite")
        if abs(self.curl) > math.tau:
            raise ValueError("curl must stay within two radians turns")
        if not 0 <= self.wobble <= 1:
            raise ValueError("wobble must be between 0 and 1")
        if not _finite(self.branch_angle_min, self.branch_angle_max):
            raise ValueError("branch angles must be finite")
        if not 0 <= self.branch_angle_min <= self.branch_angle_max <= math.pi:
            raise ValueError("branch angles must satisfy 0 <= min <= max <= pi")
        for name, low, high in (
            ("length decay", self.length_decay_min, self.length_decay_max),
            ("width decay", self.width_decay_min, self.width_decay_max),
        ):
            if not _finite(low, high) or not 0 < low <= high <= 1:
                raise ValueError(f"{name} must satisfy 0 < min <= max <= 1")

        if not 2 <= self.segments <= 8:
            raise ValueError("segments must be between 2 and 8")
        if not 2 <= self.samples_per_segment <= 16:
            raise ValueError("samples_per_segment must be between 2 and 16")
        if not _finite(self.growth_duration, self.growth_decay, self.growth_jitter):
            raise ValueError("growth values must be finite")
        if not 0 < self.growth_duration <= 1:
            raise ValueError("growth_duration must be between 0 and 1")
        if not 0 < self.growth_decay <= 1:
            raise ValueError("growth_decay must be between 0 and 1")
        if not 0 <= self.growth_jitter <= 0.15:
            raise ValueError("growth_jitter must be between 0 and 0.15")

        if self.max_branches < 1:
            raise ValueError("max_branches must be at least 1")
        if self.max_points < 3:
            raise ValueError("max_points must be at least 3")
        if not 1 <= self.max_attempts <= 64:
            raise ValueError("max_attempts must be between 1 and 64")
        if self.min_branch_length <= 0:
            raise ValueError("min_branch_length must be positive")
        if self.min_branch_width <= 0 or self.min_branch_width > self.base_width:
            raise ValueError("min_branch_width must be within the base width")
        if self.safe_margin < 0:
            raise ValueError("safe_margin cannot be negative")
        for zone in self.keep_out:
            if not isinstance(zone, KeepOut):
                raise TypeError("keep_out entries must be KeepOut instances")


def preview_config(seed: str = "SX-TENDRIL-PREVIEW-V1") -> TendrilConfig:
    """The Phase 2B diagnostic specimen: one tree, four growth states."""
    return TendrilConfig(
        root_seed=seed,
        bounds=Bounds(600, 360, 18),
        origin=(520.0, 320.0),
        base_angle=math.radians(205.0),
        depth=4,
        children_min=1,
        children_max=3,
        length_min=120.0,
        length_max=190.0,
        base_width=23.0,
        tip_width=0.7,
        curl=0.78,
        wobble=0.17,
        branch_angle_min=0.34,
        branch_angle_max=1.08,
        length_decay_min=0.62,
        length_decay_max=0.82,
        width_decay_min=0.52,
        width_decay_max=0.70,
        segments=5,
        samples_per_segment=7,
        growth_duration=0.54,
        growth_decay=0.86,
        growth_jitter=0.03,
        max_branches=52,
        max_points=6000,
        max_attempts=24,
        safe_margin=5.0,
        keep_out=(
            KeepOut.circle(370.0, 130.0, 35.0, margin=5.0),
        ),
    )
