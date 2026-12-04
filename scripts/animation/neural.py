"""Deterministic organic neural graph generation.

The graph is the simulation layer: stable topology, seeded node placement,
bounded degree, curved synapses and a deterministic pulse schedule. Rendering
and SMIL compilation live in :mod:`scripts.animation.scenes`, which keeps this
module independent of SVG markup.

Design rules:

* the topology never changes during playback;
* node density and degree are hard-capped;
* edges are curved and occasionally long, so the field reads as tissue rather
  than a nearest-neighbour mesh;
* every pulse has a stable schedule derived from the root seed.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from typing import Iterable, Sequence

from scripts.animation.config import Bounds, KeepOut, Point
from scripts.animation.rng import stream, stream_id
from scripts.build.geometry import n
from scripts.build.svgkit import n as fmt


class NeuralGenerationError(RuntimeError):
    """Raised when a valid graph cannot be produced."""


@dataclass(frozen=True)
class NeuralConfig:
    """Contract for one neural field."""

    root_seed: str = "SX-NEURAL-FIELD-V1"
    width: float = 1200.0
    height: float = 620.0
    margin: float = 46.0
    node_count: int = 54
    edge_limit: int = 82
    max_degree: int = 4
    min_distance: float = 48.0
    cluster_count: int = 5
    cluster_spread: float = 105.0
    long_edges: int = 8
    pulse_count: int = 18
    pulse_width: float = 1.55
    root_pulse: bool = True
    keep_out: tuple[KeepOut, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "keep_out", tuple(self.keep_out))
        if not self.root_seed:
            raise ValueError("root_seed cannot be empty")
        for name, value in (
            ("width", self.width), ("height", self.height),
            ("margin", self.margin), ("min_distance", self.min_distance),
            ("cluster_spread", self.cluster_spread),
        ):
            if not math.isfinite(float(value)) or float(value) < 0:
                raise ValueError(f"{name} must be a finite non-negative number")
        if self.width <= 2 * self.margin or self.height <= 2 * self.margin:
            raise ValueError("margins leave no drawable neural field")
        if not 6 <= self.node_count <= 180:
            raise ValueError("node_count must be between 6 and 180")
        if not 4 <= self.edge_limit <= 420:
            raise ValueError("edge_limit must be between 4 and 420")
        if not 1 <= self.max_degree <= 6:
            raise ValueError("max_degree must be between 1 and 6")
        if not 1 <= self.cluster_count <= 12:
            raise ValueError("cluster_count must be between 1 and 12")
        if not 0 <= self.long_edges <= 40:
            raise ValueError("long_edges must be between 0 and 40")
        if not 0 <= self.pulse_count <= self.edge_limit:
            raise ValueError("pulse_count must fit inside edge_limit")
        if self.pulse_width <= 0:
            raise ValueError("pulse_width must be positive")
        for zone in self.keep_out:
            if not isinstance(zone, KeepOut):
                raise TypeError("keep_out entries must be KeepOut instances")

    @property
    def bounds(self) -> Bounds:
        return Bounds(self.width, self.height, self.margin)


@dataclass(frozen=True)
class NeuralNode:
    index: int
    x: float
    y: float
    radius: float
    intensity: float
    phase: float
    drift_x: float
    drift_y: float
    degree: int
    is_hub: bool

    @property
    def point(self) -> Point:
        return (self.x, self.y)


@dataclass(frozen=True)
class NeuralEdge:
    index: int
    a: int
    b: int
    path: str
    length: float
    bend: float
    pulse: bool
    pulse_path: str
    pulse_duration: float
    pulse_begin: float
    pulse_radius: float


@dataclass(frozen=True)
class NeuralGraph:
    config: NeuralConfig
    nodes: tuple[NeuralNode, ...]
    edges: tuple[NeuralEdge, ...]
    clusters: tuple[Point, ...]
    stats: dict

    def signature(self) -> str:
        payload = json.dumps(self.as_dict(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def as_dict(self) -> dict:
        def point(value: Point) -> list[float]:
            return [round(float(value[0]), 4), round(float(value[1]), 4)]

        return {
            "seed": self.config.root_seed,
            "clusters": [point(value) for value in self.clusters],
            "nodes": [
                {
                    "index": node.index,
                    "point": point(node.point),
                    "radius": round(node.radius, 4),
                    "intensity": round(node.intensity, 4),
                    "degree": node.degree,
                    "hub": node.is_hub,
                }
                for node in self.nodes
            ],
            "edges": [
                {
                    "index": edge.index,
                    "a": edge.a,
                    "b": edge.b,
                    "path": edge.path,
                    "pulse": edge.pulse,
                }
                for edge in self.edges
            ],
            "stats": self.stats,
        }

    def degree_summary(self) -> tuple[int, int, int]:
        degrees = [node.degree for node in self.nodes]
        return (min(degrees), max(degrees), sum(degrees))


def _curve(a: Point, b: Point, bend: float) -> str:
    """A shallow organic quadratic between two nodes."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    cx, cy = mx - dy * bend, my + dx * bend
    return f"M{fmt(a[0])} {fmt(a[1])}Q{fmt(cx)} {fmt(cy)} {fmt(b[0])} {fmt(b[1])}"


_QUADRATIC_RE = re.compile(
    r"^M\s*([-+0-9.eE]+)\s+([-+0-9.eE]+)\s*"
    r"Q\s*([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+"
    r"([-+0-9.eE]+)\s+([-+0-9.eE]+)$"
)


def quadratic_point(path: str, t: float) -> Point:
    """Evaluate a scene's ``M…Q…`` edge at parameter ``t`` in ``[0, 1]``."""
    match = _QUADRATIC_RE.match(path.strip())
    if not match:
        raise ValueError("not a quadratic edge path")
    x0, y0, cx, cy, x1, y1 = (float(value) for value in match.groups())
    t = max(0.0, min(1.0, float(t)))
    u = 1.0 - t
    return (
        u * u * x0 + 2 * u * t * cx + t * t * x1,
        u * u * y0 + 2 * u * t * cy + t * t * y1,
    )


def point_along_edge(edge: "NeuralEdge", fraction: float,
                     samples: int = 48) -> Point:
    """Return the point at a normalized distance along an edge.

    SMIL ``animateMotion`` moves at a paced rate, which is arc-length based.
    Sampling the quadratic here keeps the static frame aligned with the
    animated pulse positions.
    """
    fraction = max(0.0, min(1.0, float(fraction)))
    count = max(8, int(samples))
    points = [quadratic_point(edge.path, index / count) for index in range(count + 1)]
    lengths = [0.0]
    for start, end in zip(points, points[1:]):
        lengths.append(lengths[-1] + _distance(start, end))
    total = lengths[-1]
    if total <= 1e-9:
        return points[0]
    target = total * fraction
    for index in range(len(lengths) - 1):
        if lengths[index + 1] >= target:
            span = lengths[index + 1] - lengths[index]
            local = 0.0 if span <= 0 else (target - lengths[index]) / span
            start, end = points[index], points[index + 1]
            return (
                start[0] + (end[0] - start[0]) * local,
                start[1] + (end[1] - start[1]) * local,
            )
    return points[-1]


def _distance(a: Point, b: Point) -> float:
    return math.hypot(b[0] - a[0], b[1] - a[1])


def _inside(point: Point, config: NeuralConfig) -> bool:
    bounds = config.bounds
    if not bounds.contains(point, 0.0):
        return False
    return not any(zone.contains(point) for zone in config.keep_out)


def _place_nodes(config: NeuralConfig) -> tuple[tuple[Point, ...], tuple[Point, ...]]:
    rng = stream(config.root_seed, "neural:placement")
    bounds = config.bounds
    clusters: list[Point] = []
    for index in range(config.cluster_count):
        for _ in range(80):
            candidate = (
                rng.uniform(bounds.min_x + config.cluster_spread * .35,
                            bounds.max_x - config.cluster_spread * .35),
                rng.uniform(bounds.min_y + config.cluster_spread * .35,
                            bounds.max_y - config.cluster_spread * .35),
            )
            if _inside(candidate, config) and all(
                _distance(candidate, other) > config.cluster_spread * 1.45
                for other in clusters
            ):
                clusters.append(candidate)
                break
    if not clusters:
        clusters = [(config.width / 2, config.height / 2)]

    positions: list[Point] = []
    attempts = 0
    min_distance = config.min_distance
    while len(positions) < config.node_count and attempts < config.node_count * 400:
        attempts += 1
        if attempts % (config.node_count * 8) == 0 and min_distance > 24:
            min_distance *= .92
        if rng.random() < .24:
            candidate = (
                rng.uniform(bounds.min_x, bounds.max_x),
                rng.uniform(bounds.min_y, bounds.max_y),
            )
        else:
            cx, cy = clusters[rng.randrange(len(clusters))]
            angle = rng.random() * math.tau
            radius = abs(rng.gauss(0.0, config.cluster_spread * .62))
            candidate = (
                cx + math.cos(angle) * radius,
                cy + math.sin(angle) * radius * .78,
            )
        if not _inside(candidate, config):
            continue
        if any(_distance(candidate, other) < min_distance for other in positions):
            continue
        positions.append(candidate)

    if len(positions) < max(6, int(config.node_count * .65)):
        raise NeuralGenerationError(
            f"only placed {len(positions)} of {config.node_count} neural nodes"
        )

    # Small seeded relaxation removes accidental spokes without destroying the
    # cluster silhouette. Two passes are enough and remain deterministic.
    for _ in range(2):
        moved: list[Point] = []
        for index, point in enumerate(positions):
            neighbours = sorted(
                (other for other in positions if other is not point),
                key=lambda other: _distance(point, other),
            )[:4]
            if not neighbours:
                moved.append(point)
                continue
            ax = sum(other[0] for other in neighbours) / len(neighbours)
            ay = sum(other[1] for other in neighbours) / len(neighbours)
            candidate = (point[0] * .84 + ax * .16, point[1] * .84 + ay * .16)
            if _inside(candidate, config) and all(
                _distance(candidate, other) > config.min_distance * .72
                for j, other in enumerate(positions)
                if j != index
            ):
                moved.append(candidate)
            else:
                moved.append(point)
        positions = moved

    return tuple(positions), tuple(clusters)


def _components(count: int, edges: Iterable[tuple[int, int]]) -> list[list[int]]:
    parent = list(range(count))

    def find(value: int) -> int:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for a, b in edges:
        union(a, b)
    groups: dict[int, list[int]] = {}
    for index in range(count):
        groups.setdefault(find(index), []).append(index)
    return list(groups.values())


def build_neural_graph(config: NeuralConfig | None = None) -> NeuralGraph:
    """Build one deterministic, bounded neural field."""
    config = config or NeuralConfig()
    positions, clusters = _place_nodes(config)
    count = len(positions)
    rng = stream(config.root_seed, "neural:edges")

    degree = [0] * count
    adjacency: set[tuple[int, int]] = set()
    edges_raw: list[tuple[int, int]] = []

    def add_edge(a: int, b: int) -> bool:
        if a == b or len(edges_raw) >= config.edge_limit:
            return False
        key = (a, b) if a < b else (b, a)
        if key in adjacency:
            return False
        if degree[a] >= config.max_degree or degree[b] >= config.max_degree:
            return False
        adjacency.add(key)
        edges_raw.append(key)
        degree[a] += 1
        degree[b] += 1
        return True

    pair_order = sorted(
        (
            (_distance(positions[a], positions[b]), a, b)
            for a in range(count)
            for b in range(a + 1, count)
        ),
        key=lambda entry: (round(entry[0], 4), entry[1], entry[2]),
    )
    # Leave room for the inter-lobe bridges. Filling every slot with nearest
    # neighbours first can strand whole lobes once the edge budget is spent.
    reserve = min(12, max(4, config.cluster_count + 1))
    nearest_target = max(1, config.edge_limit - reserve)
    for _distance_value, a, b in pair_order:
        if len(edges_raw) >= nearest_target:
            break
        add_edge(a, b)

    # Bridge disconnected lobes with the shortest legal connection so the
    # organism is one body, not a scatter of independent islands.
    while len(edges_raw) < config.edge_limit:
        groups = _components(count, edges_raw)
        if len(groups) <= 1:
            break
        best: tuple[float, int, int] | None = None
        for left_index, left in enumerate(groups):
            for right in groups[left_index + 1:]:
                for a in left:
                    for b in right:
                        key = (a, b) if a < b else (b, a)
                        if key in adjacency:
                            continue
                        distance = _distance(positions[a], positions[b])
                        # Prefer endpoints that still have degree headroom,
                        # then fall back to the least-connected pair.
                        penalty = 0.0
                        if degree[a] >= config.max_degree or degree[b] >= config.max_degree:
                            penalty = 1_000_000.0
                        candidate = (distance + penalty, a, b)
                        if best is None or candidate < best:
                            best = candidate
        if best is None:
            break
        _value, a, b = best
        if not add_edge(a, b):
            key = (a, b) if a < b else (b, a)
            if key in adjacency:
                break
            adjacency.add(key)
            edges_raw.append(key)
            degree[a] += 1
            degree[b] += 1

    # Spend the remaining budget on the nearest legal pairs.
    for _distance_value, a, b in pair_order:
        if len(edges_raw) >= config.edge_limit:
            break
        add_edge(a, b)

    # Long-range bridges create the cinematic "signal across tissue" reading.
    for _ in range(config.long_edges):
        if len(edges_raw) >= config.edge_limit:
            break
        candidates: list[tuple[float, int, int]] = []
        for a in range(count):
            for b in range(a + 1, count):
                key = (a, b)
                if key in adjacency:
                    continue
                if degree[a] >= config.max_degree or degree[b] >= config.max_degree:
                    continue
                distance = _distance(positions[a], positions[b])
                if distance > config.min_distance * 3.1:
                    candidates.append((distance, a, b))
        if not candidates:
            break
        candidates.sort(key=lambda entry: (entry[0], entry[1], entry[2]))
        # Bias towards upper-middle distances while keeping the pick stable.
        pick = candidates[min(len(candidates) - 1, int(len(candidates) * (.35 + rng.random() * .3)))]
        add_edge(pick[1], pick[2])

    max_degree = max(degree)
    nodes: list[NeuralNode] = []
    for index, point in enumerate(positions):
        node_rng = stream(config.root_seed, f"neural:node:{index}")
        centrality = degree[index] / max(1, max_degree)
        radius = 1.9 + 3.0 * math.sqrt(centrality) + node_rng.uniform(0.0, 1.1)
        intensity = max(0.0, min(1.0, .24 + .62 * centrality + node_rng.uniform(-.16, .18)))
        phase = node_rng.random()
        drift_x = node_rng.uniform(-1.3, 1.3)
        drift_y = node_rng.uniform(-1.1, 1.1)
        nodes.append(
            NeuralNode(
                index=index,
                x=round(point[0], 4),
                y=round(point[1], 4),
                radius=round(radius, 4),
                intensity=round(intensity, 4),
                phase=round(phase, 6),
                drift_x=round(drift_x, 4),
                drift_y=round(drift_y, 4),
                degree=degree[index],
                is_hub=degree[index] == max_degree and max_degree >= 3,
            )
        )

    edges: list[NeuralEdge] = []
    pulse_slots = set()
    if config.pulse_count and edges_raw:
        step = max(1, len(edges_raw) / float(config.pulse_count))
        for index in range(config.pulse_count):
            pulse_slots.add(min(len(edges_raw) - 1, int(index * step)))
    for index, (a, b) in enumerate(edges_raw):
        edge_rng = stream(config.root_seed, f"neural:edge:{a}:{b}")
        bend = edge_rng.uniform(-.17, .17)
        path = _curve(positions[a], positions[b], bend)
        reverse = edge_rng.random() < .5
        pulse_path = (
            _curve(positions[b], positions[a], -bend if reverse else bend)
            if reverse
            else path
        )
        duration = round(edge_rng.uniform(3.0, 5.8), 3)
        pulse_begin = round(-edge_rng.random() * duration, 3)
        edges.append(
            NeuralEdge(
                index=index,
                a=a,
                b=b,
                path=path,
                length=round(_distance(positions[a], positions[b]), 4),
                bend=round(bend, 4),
                pulse=index in pulse_slots,
                pulse_path=pulse_path,
                pulse_duration=duration,
                pulse_begin=pulse_begin,
                pulse_radius=round(edge_rng.uniform(1.0, 1.9), 3),
            )
        )

    stats = {
        "requested_nodes": config.node_count,
        "nodes": len(nodes),
        "edges": len(edges),
        "pulses": sum(1 for edge in edges if edge.pulse),
        "min_degree": min(degree),
        "max_degree": max(degree),
        "seed_digest": stream_id(config.root_seed, "neural"),
    }
    return NeuralGraph(
        config=config,
        nodes=tuple(nodes),
        edges=tuple(edges),
        clusters=clusters,
        stats=stats,
    )


__all__ = [
    "NeuralConfig",
    "NeuralEdge",
    "NeuralGenerationError",
    "NeuralGraph",
    "NeuralNode",
    "build_neural_graph",
    "point_along_edge",
    "quadratic_point",
]
