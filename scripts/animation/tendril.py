"""Deterministic recursive tendril tree generation.

The engine produces geometry, not animation markup. Phase 2C will compile the
growth states and deformation states into SMIL; Phase 2B keeps the contract
small and testable.
"""
from __future__ import annotations

import hashlib
import json
import math
from bisect import bisect_right
from dataclasses import dataclass, field
from typing import Iterator, Sequence

from scripts.build.geometry import (
    catmull_rom,
    dist,
    lerp_pt,
    ribbon_path,
    ribbon_polygon,
    smooth_open,
    tendril_anchors,
    unit,
    width_profile,
)
from scripts.animation.config import Point, Taper, TendrilConfig
from scripts.animation.rng import stream, stream_id


class TendrilGenerationError(RuntimeError):
    """Raised when no valid root tendril can be produced."""


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _smoothstep(value: float) -> float:
    value = _clamp(value)
    return value * value * (3.0 - 2.0 * value)


def _finite(*values: float) -> bool:
    return all(math.isfinite(float(value)) for value in values)


def _dedupe(points: Sequence[Point], epsilon: float = 0.35) -> tuple[Point, ...]:
    if not points:
        return ()
    out: list[Point] = [points[0]]
    for point in points[1:]:
        if dist(out[-1], point) >= epsilon:
            out.append(point)
    if len(out) < len(points) and dist(out[-1], points[-1]) > 1e-9:
        out.append(points[-1])
    return tuple(out)


def _polyline_length(points: Sequence[Point]) -> float:
    return sum(dist(a, b) for a, b in zip(points, points[1:]))


def _cumulative_lengths(points: Sequence[Point]) -> tuple[float, ...]:
    values = [0.0]
    for a, b in zip(points, points[1:]):
        values.append(values[-1] + dist(a, b))
    return tuple(values)


def _sample_at_fraction(points: Sequence[Point], fraction: float) -> Point:
    if len(points) == 1:
        return points[0]
    cumulative = _cumulative_lengths(points)
    total = cumulative[-1]
    target = _clamp(fraction) * total
    index = min(bisect_right(cumulative, target) - 1, len(points) - 2)
    segment = cumulative[index + 1] - cumulative[index]
    if segment <= 1e-9:
        return points[index]
    return lerp_pt(points[index], points[index + 1], (target - cumulative[index]) / segment)


def _tangent_at_fraction(points: Sequence[Point], fraction: float) -> Point:
    if len(points) < 2:
        return (1.0, 0.0)
    before = _sample_at_fraction(points, max(0.0, fraction - 0.015))
    after = _sample_at_fraction(points, min(1.0, fraction + 0.015))
    tangent = unit((after[0] - before[0], after[1] - before[1]))
    if tangent == (0.0, 0.0):
        return unit((points[-1][0] - points[0][0], points[-1][1] - points[0][1]))
    return tangent


def _sample_by_length(points: Sequence[Point], length: float, count: int) -> tuple[Point, ...]:
    """Resample a polyline by arc length, preserving both endpoints."""
    if count <= 1:
        return (points[0],)
    cumulative = _cumulative_lengths(points)
    total = cumulative[-1]
    target_total = _clamp(length, 0.0, total)
    out: list[Point] = []
    segment_index = 0
    for index in range(count):
        target = target_total * index / (count - 1)
        while (
            segment_index < len(cumulative) - 2
            and cumulative[segment_index + 1] < target
        ):
            segment_index += 1
        if segment_index >= len(points) - 1:
            out.append(points[-1])
            continue
        segment = cumulative[segment_index + 1] - cumulative[segment_index]
        if segment <= 1e-9:
            out.append(points[segment_index])
        else:
            out.append(
                lerp_pt(
                    points[segment_index],
                    points[segment_index + 1],
                    (target - cumulative[segment_index]) / segment,
                )
            )
    return tuple(out)


def _widths(count: int, taper: Taper, base_width: float) -> tuple[float, ...]:
    return tuple(
        width_profile(
            count,
            base_width,
            taper.tip_width,
            taper.bias,
            taper.belly,
        )
    )


@dataclass(frozen=True)
class TendrilState:
    """One branch at one growth fraction."""

    path: str
    depth: int
    growth: float
    spine: tuple[Point, ...]
    widths: tuple[float, ...]
    ribbon: str
    vein: str
    length: float

    @property
    def tip(self) -> Point:
        return self.spine[-1]


@dataclass
class TendrilNode:
    """A branch with full geometry and a bounded growth window."""

    path: str
    depth: int
    attach_fraction: float
    growth_start: float
    growth_end: float
    spine: tuple[Point, ...]
    widths: tuple[float, ...]
    ribbon: str
    vein: str
    length: float
    base_width: float
    angle: float
    taper: Taper
    children: list["TendrilNode"] = field(default_factory=list)

    @property
    def tip(self) -> Point:
        return self.spine[-1]

    def walk(self) -> Iterator["TendrilNode"]:
        yield self
        for child in self.children:
            yield from child.walk()

    def local_growth(self, time: float) -> float:
        time = _clamp(time)
        span = self.growth_end - self.growth_start
        if span <= 1e-9:
            return 1.0 if time >= self.growth_end else 0.0
        return _clamp((time - self.growth_start) / span)

    def state(self, time: float, parent_growth: float = 1.0) -> TendrilState | None:
        local = self.local_growth(time)
        if local <= 0.002:
            return None
        gate = 1.0
        if self.depth > 0:
            if parent_growth <= self.attach_fraction:
                return None
            gate = _smoothstep(
                (parent_growth - self.attach_fraction)
                / max(1e-6, 1.0 - self.attach_fraction)
            )
        effective = local * gate
        if effective <= 0.002:
            return None
        if effective >= 0.998:
            return TendrilState(
                path=self.path,
                depth=self.depth,
                growth=1.0,
                spine=self.spine,
                widths=self.widths,
                ribbon=self.ribbon,
                vein=self.vein,
                length=self.length,
            )

        count = max(3, min(len(self.spine), int(math.ceil(len(self.spine) * effective)) + 1))
        cut_length = self.length * effective
        spine = _sample_by_length(self.spine, cut_length, count)
        widths = _widths(count, self.taper, self.base_width)
        return TendrilState(
            path=self.path,
            depth=self.depth,
            growth=effective,
            spine=spine,
            widths=widths,
            ribbon=ribbon_path(spine, widths),
            vein=smooth_open(spine),
            length=cut_length,
        )


@dataclass(frozen=True)
class TendrilStats:
    branches: int
    points: int
    max_depth: int
    rejected_attempts: int
    truncated_branches: int
    total_length: float
    seed_digest: str


@dataclass(frozen=True)
class TendrilTree:
    root: TendrilNode
    config: TendrilConfig
    stats: TendrilStats

    def nodes(self) -> tuple[TendrilNode, ...]:
        return tuple(self.root.walk())

    def states(self, time: float) -> tuple[TendrilState, ...]:
        time = _clamp(time)
        out: list[TendrilState] = []

        def visit(node: TendrilNode, parent_growth: float) -> None:
            state = node.state(time, parent_growth)
            if state is not None:
                out.append(state)
            next_growth = state.growth if state is not None else 0.0
            for child in node.children:
                visit(child, next_growth)

        visit(self.root, 1.0)
        return tuple(out)

    def as_dict(self) -> dict:
        def point(value: Point) -> list[float]:
            return [round(float(value[0]), 6), round(float(value[1]), 6)]

        def node_dict(node: TendrilNode) -> dict:
            return {
                "path": node.path,
                "depth": node.depth,
                "attach_fraction": round(node.attach_fraction, 6),
                "growth_start": round(node.growth_start, 6),
                "growth_end": round(node.growth_end, 6),
                "spine": [point(value) for value in node.spine],
                "widths": [round(float(value), 6) for value in node.widths],
                "ribbon": node.ribbon,
                "vein": node.vein,
                "length": round(node.length, 6),
                "base_width": round(node.base_width, 6),
                "angle": round(node.angle, 6),
                "children": [node_dict(child) for child in node.children],
            }

        return {
            "seed": self.config.root_seed,
            "stats": {
                "branches": self.stats.branches,
                "points": self.stats.points,
                "max_depth": self.stats.max_depth,
                "rejected_attempts": self.stats.rejected_attempts,
                "truncated_branches": self.stats.truncated_branches,
                "total_length": round(self.stats.total_length, 6),
                "seed_digest": self.stats.seed_digest,
            },
            "root": node_dict(self.root),
        }

    def signature(self) -> str:
        payload = json.dumps(self.as_dict(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class _Builder:
    def __init__(self, config: TendrilConfig):
        self.config = config
        self.branch_count = 0
        self.point_count = 0
        self.max_depth_seen = 0
        self.rejected_attempts = 0
        self.truncated_branches = 0
        self.total_length = 0.0

    def build(self) -> TendrilTree:
        branch_rng = stream(self.config.root_seed, "branch:root")
        root_length = branch_rng.uniform(self.config.length_min, self.config.length_max)
        root = self._build_node(
            path="root",
            depth=0,
            base=self.config.origin,
            angle=self.config.base_angle,
            length=root_length,
            width=self.config.base_width,
            attach_fraction=0.0,
            growth_start=0.0,
            growth_end=min(1.0, self.config.growth_duration),
        )
        if root is None:
            raise TendrilGenerationError(
                "no valid root tendril could be generated inside the configured bounds"
            )
        stats = TendrilStats(
            branches=self.branch_count,
            points=self.point_count,
            max_depth=self.max_depth_seen,
            rejected_attempts=self.rejected_attempts,
            truncated_branches=self.truncated_branches,
            total_length=self.total_length,
            seed_digest=stream_id(self.config.root_seed, "tree"),
        )
        return TendrilTree(root=root, config=self.config, stats=stats)

    def _build_node(
        self,
        path: str,
        depth: int,
        base: Point,
        angle: float,
        length: float,
        width: float,
        attach_fraction: float,
        growth_start: float,
        growth_end: float,
    ) -> TendrilNode | None:
        if self.branch_count >= self.config.max_branches:
            return None
        estimated_points = self.config.segments * self.config.samples_per_segment + 1
        if self.point_count + estimated_points > self.config.max_points:
            return None
        if length < self.config.min_branch_length or width < self.config.min_branch_width:
            return None

        grown = self._grow_spine(path, base, angle, length, width)
        if grown is None:
            return None
        spine, widths, actual_length, actual_angle = grown

        node = TendrilNode(
            path=path,
            depth=depth,
            attach_fraction=attach_fraction,
            growth_start=growth_start,
            growth_end=growth_end,
            spine=spine,
            widths=widths,
            ribbon=ribbon_path(spine, widths),
            vein=smooth_open(spine),
            length=actual_length,
            base_width=width,
            angle=actual_angle,
            taper=self.config.taper,
        )
        self.branch_count += 1
        self.point_count += len(spine)
        self.max_depth_seen = max(self.max_depth_seen, depth)
        self.total_length += actual_length

        if depth >= self.config.depth:
            return node

        branch_rng = stream(self.config.root_seed, f"branch:{path}")
        desired_children = branch_rng.randint(self.config.children_min, self.config.children_max)
        remaining = max(0, self.config.max_branches - self.branch_count)
        desired_children = min(desired_children, remaining)

        for index in range(desired_children):
            attach = branch_rng.uniform(0.40, 0.88)
            child_base = _sample_at_fraction(spine, attach)
            tangent = _tangent_at_fraction(spine, attach)
            parent_angle = math.atan2(tangent[1], tangent[0])
            side = -1.0 if index % 2 == 0 else 1.0
            offset = (
                side * branch_rng.uniform(
                    self.config.branch_angle_min,
                    self.config.branch_angle_max,
                )
                + branch_rng.uniform(-0.10, 0.10)
            )
            child_angle = parent_angle + offset
            child_length = (
                actual_length
                * branch_rng.uniform(
                    self.config.length_decay_min,
                    self.config.length_decay_max,
                )
                * (1.0 - 0.04 * depth)
            )
            child_width = max(
                self.config.min_branch_width,
                width
                * branch_rng.uniform(
                    self.config.width_decay_min,
                    self.config.width_decay_max,
                ),
            )
            child_start = (
                growth_start
                + (growth_end - growth_start) * attach
                + branch_rng.uniform(
                    -self.config.growth_jitter,
                    self.config.growth_jitter,
                )
            )
            child_start = _clamp(child_start)
            child_end = min(
                1.0,
                child_start
                + self.config.growth_duration
                * (self.config.growth_decay ** depth)
                + branch_rng.uniform(-0.03, 0.03),
            )
            if child_end <= child_start + 0.04:
                child_end = min(1.0, child_start + 0.04)

            child = self._build_node(
                path=f"{path}/{index}",
                depth=depth + 1,
                base=child_base,
                angle=child_angle,
                length=child_length,
                width=child_width,
                attach_fraction=attach,
                growth_start=child_start,
                growth_end=child_end,
            )
            if child is not None:
                node.children.append(child)

        return node

    def _point_valid(self, point: Point, width: float) -> bool:
        margin = width * 0.5 + self.config.safe_margin
        if not self.config.bounds.contains(point, margin):
            return False
        for zone in self.config.keep_out:
            if zone.contains(point, width * 0.5):
                return False
        return True

    def _spine_valid(self, spine: Sequence[Point], widths: Sequence[float]) -> bool:
        if len(spine) < 3 or len(widths) != len(spine):
            return False
        for point, width in zip(spine, widths):
            if not self._point_valid(point, width):
                return False
        for index, (start, end) in enumerate(zip(spine, spine[1:])):
            segment_width = max(widths[index], widths[index + 1])
            for zone in self.config.keep_out:
                if zone.intersects_segment(start, end, segment_width * 0.5):
                    return False
        polygon = ribbon_polygon(spine, widths)
        for point in polygon:
            if not self.config.bounds.contains(point, self.config.safe_margin):
                return False
            for zone in self.config.keep_out:
                if zone.contains(point):
                    return False
        for start, end in zip(polygon, polygon[1:] + polygon[:1]):
            for zone in self.config.keep_out:
                if zone.intersects_segment(start, end):
                    return False
        return True

    def _valid_prefix(self, spine: Sequence[Point], widths: Sequence[float]) -> int:
        for count in range(3, len(spine) + 1):
            if not self._spine_valid(spine[:count], widths[:count]):
                return count - 1
        return len(spine)

    def _grow_spine(
        self,
        path: str,
        base: Point,
        angle: float,
        length: float,
        width: float,
    ) -> tuple[tuple[Point, ...], tuple[float, ...], float, float] | None:
        if not self._point_valid(base, width):
            return None

        for attempt in range(self.config.max_attempts):
            local_length = length * (0.88 ** attempt)
            if local_length < self.config.min_branch_length:
                break
            rng = stream(self.config.root_seed, f"shape:{path}:{attempt}")
            local_angle = angle + rng.uniform(-0.14, 0.14) * min(1.0, attempt / 3.0)
            local_curl = self.config.curl * (1.0 - 0.05 * attempt)
            local_wobble = self.config.wobble * (1.0 - 0.04 * attempt)
            anchors = tendril_anchors(
                base,
                local_angle,
                local_length,
                local_curl,
                rng,
                local_wobble,
                self.config.segments,
            )
            spine = _dedupe(
                catmull_rom(
                    anchors,
                    per_seg=self.config.samples_per_segment,
                    closed=False,
                )
            )
            if len(spine) < 4:
                self.rejected_attempts += 1
                continue
            widths = _widths(len(spine), self.config.taper, width)
            if self._spine_valid(spine, widths):
                return spine, widths, _polyline_length(spine), local_angle

            prefix = self._valid_prefix(spine, widths)
            if prefix >= 4:
                cut_spine = spine[:prefix]
                cut_widths = _widths(len(cut_spine), self.config.taper, width)
                if self._spine_valid(cut_spine, cut_widths):
                    self.truncated_branches += 1
                    return (
                        cut_spine,
                        cut_widths,
                        _polyline_length(cut_spine),
                        local_angle,
                    )
            self.rejected_attempts += 1

        # Last-resort short branch: straight, inward-facing, fully checked.
        fallback_length = min(
            length,
            max(self.config.min_branch_length * 2.0, self.config.length_min * 0.6),
        )
        fallback_angle = angle + (math.pi if math.cos(angle) > 0 else 0.0)
        fallback_angle += 0.18 * (1.0 if path.count("/") % 2 else -1.0)
        rng = stream(self.config.root_seed, f"fallback:{path}")
        anchors = tendril_anchors(
            base,
            fallback_angle,
            fallback_length,
            self.config.curl * 0.35,
            rng,
            self.config.wobble * 0.35,
            max(2, self.config.segments - 2),
        )
        spine = _dedupe(
            catmull_rom(anchors, per_seg=self.config.samples_per_segment, closed=False)
        )
        if len(spine) >= 4:
            widths = _widths(len(spine), self.config.taper, width)
            if self._spine_valid(spine, widths):
                return spine, widths, _polyline_length(spine), fallback_angle
        return None


def build_tendril_tree(config: TendrilConfig | None = None) -> TendrilTree:
    """Build one deterministic, bounds-checked tendril tree."""
    return _Builder(config or TendrilConfig()).build()
