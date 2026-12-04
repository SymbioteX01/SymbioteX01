#!/usr/bin/env python3
"""Validate the Phase 2B tendril engine and its still preview.

This validator is independent of the unit tests. It rebuilds the specimen,
checks the geometry contract, parses the generated SVG, and verifies that a
second build is byte-identical.

Usage:
    python scripts/animation/validate.py
"""
from __future__ import annotations

import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.animation.config import TendrilConfig, preview_config
from scripts.animation.preview import PreviewBuild, build_preview
from scripts.animation.tendril import TendrilNode, TendrilTree, build_tendril_tree
from scripts.build.geometry import ribbon_polygon

PASSES = 0
FAILURES: list[str] = []

_COMMAND_RE = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)")
_NUMBER_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_ARITY = {
    "M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4,
    "Q": 4, "T": 2, "A": 7, "Z": 0,
}
_FORBIDDEN_TAGS = {
    "script", "foreignobject", "iframe", "image", "audio", "video",
    "canvas", "object", "embed",
}


def check(condition: bool, message: str) -> bool:
    global PASSES
    if condition:
        PASSES += 1
        return True
    FAILURES.append(message)
    return False


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _polyline_length(points: tuple[tuple[float, float], ...]) -> float:
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def _point_segment_distance(point: tuple[float, float],
                            start: tuple[float, float],
                            end: tuple[float, float]) -> float:
    px, py = point
    ax, ay = start
    bx, by = end
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def validate_path_data(d: str) -> tuple[bool, str]:
    """Check SVG path command grammar and numeric finiteness."""
    if not d or not d.strip():
        return False, "empty path"
    if "nan" in d.lower() or "inf" in d.lower():
        return False, "non-finite token"
    stripped = d.lstrip()
    if not stripped or stripped[0] not in "Mm":
        return False, "path does not start with moveto"
    position = 0
    commands = 0
    for match in _COMMAND_RE.finditer(d):
        if d[position:match.start()].strip(" ,\t\r\n"):
            return False, "unexpected characters between commands"
        command = match.group(1)
        args = match.group(2)
        numbers = _NUMBER_RE.findall(args)
        remainder = _NUMBER_RE.sub("", args).strip(" ,\t\r\n")
        if remainder:
            return False, f"unexpected characters in {command} arguments"
        if command in "Zz":
            if numbers:
                return False, "closepath carries coordinates"
        else:
            arity = _ARITY[command.upper()]
            if not numbers or len(numbers) % arity:
                return False, f"wrong coordinate count for {command}"
        for number in numbers:
            try:
                if not math.isfinite(float(number)):
                    return False, "non-finite coordinate"
            except ValueError:
                return False, "unparseable coordinate"
        commands += 1
        position = match.end()
    if not commands:
        return False, "no commands"
    if d[position:].strip(" ,\t\r\n"):
        return False, "trailing characters"
    return True, ""


def _validate_node(node: TendrilNode, config: TendrilConfig,
                   parent: TendrilNode | None, seen: set[str]) -> None:
    label = node.path or "<empty>"
    check(bool(node.path) and node.path not in seen, f"duplicate or empty path: {label}")
    seen.add(node.path)
    check(0 <= node.depth <= config.depth, f"depth outside limit: {label}")
    check(0.0 <= node.growth_start <= node.growth_end <= 1.0,
          f"invalid growth window: {label}")
    check(node.local_growth(node.growth_start) == 0.0,
          f"growth start does not map to zero: {label}")
    check(node.local_growth(node.growth_end) == 1.0,
          f"growth end does not map to one: {label}")
    check(len(node.spine) >= 3, f"spine has fewer than three points: {label}")
    check(len(node.widths) == len(node.spine),
          f"width/spine length mismatch: {label}")
    check(all(math.isfinite(value) for point in node.spine for value in point),
          f"non-finite spine coordinate: {label}")
    check(all(math.isfinite(value) for value in node.widths),
          f"non-finite width: {label}")
    check(all(value > 0 for value in node.widths),
          f"non-positive width: {label}")
    check(node.widths[0] > node.widths[-1],
          f"taper does not narrow: {label}")
    check(node.taper == config.taper,
          f"node taper does not match owning config: {label}")
    check(abs(node.widths[-1] - config.tip_width) <= 1e-9,
          f"tip width does not match config: {label}")
    check(abs(_polyline_length(node.spine) - node.length) <= 1e-6,
          f"stored length does not match spine: {label}")

    ribbon_ok, ribbon_error = validate_path_data(node.ribbon)
    check(ribbon_ok, f"invalid ribbon path {label}: {ribbon_error}")
    check(node.ribbon.strip().endswith("Z"),
          f"ribbon path is not closed: {label}")
    vein_ok, vein_error = validate_path_data(node.vein)
    check(vein_ok, f"invalid vein path {label}: {vein_error}")
    check(node.vein.strip().startswith("M"),
          f"vein path does not start with moveto: {label}")
    check(not node.vein.strip().endswith("Z"),
          f"vein path should remain open: {label}")

    spine_in_bounds = all(
        config.bounds.contains(point, width * 0.5 + config.safe_margin)
        for point, width in zip(node.spine, node.widths)
    )
    check(spine_in_bounds, f"spine leaves bounds: {label}")

    polygon = ribbon_polygon(node.spine, node.widths)
    polygon_in_bounds = all(
        config.bounds.contains(point, config.safe_margin) for point in polygon
    )
    check(polygon_in_bounds, f"ribbon leaves bounds: {label}")

    spine_clear = all(
        not zone.contains(point, width * 0.5)
        for point, width in zip(node.spine, node.widths)
        for zone in config.keep_out
    )
    check(spine_clear, f"spine enters keep-out: {label}")

    segment_clear = all(
        not zone.intersects_segment(start, end,
                                    max(node.widths[index],
                                        node.widths[index + 1]) * 0.5)
        for index, (start, end) in enumerate(zip(node.spine, node.spine[1:]))
        for zone in config.keep_out
    )
    check(segment_clear, f"spine segment enters keep-out: {label}")

    polygon_clear = all(
        not zone.contains(point)
        for point in polygon
        for zone in config.keep_out
    )
    check(polygon_clear, f"ribbon enters keep-out: {label}")

    polygon_segment_clear = all(
        not zone.intersects_segment(start, end)
        for start, end in zip(polygon, polygon[1:] + polygon[:1])
        for zone in config.keep_out
    )
    check(polygon_segment_clear, f"ribbon edge enters keep-out: {label}")

    if parent is not None:
        check(node.depth == parent.depth + 1,
              f"child depth is not parent + 1: {label}")
        check(0.0 < node.attach_fraction <= 1.0,
              f"attach fraction outside 0..1: {label}")
        distance = min(
            _point_segment_distance(node.spine[0], start, end)
            for start, end in zip(parent.spine, parent.spine[1:])
        )
        check(distance <= 1e-6,
              f"child does not attach to parent spine: {label}")
        check(node.growth_start >= parent.growth_start - 1e-9,
              f"child starts before parent: {label}")
        check(node.base_width <= parent.base_width + 1e-9,
              f"child is wider than parent: {label}")
        check(node.length <= parent.length + 1e-6,
              f"child is longer than parent: {label}")

    for child in node.children:
        _validate_node(child, config, node, seen)


def validate_tree(tree: TendrilTree, config: TendrilConfig) -> None:
    nodes = tree.nodes()
    check(tree.stats.branches == len(nodes),
          "branch stat does not match node count")
    check(tree.stats.branches <= config.max_branches,
          "branch limit exceeded")
    check(tree.stats.points == sum(len(node.spine) for node in nodes),
          "point stat does not match spine totals")
    check(tree.stats.points <= config.max_points,
          "point limit exceeded")
    check(tree.stats.max_depth == max(node.depth for node in nodes),
          "depth stat does not match nodes")
    check(tree.stats.max_depth <= config.depth,
          "depth limit exceeded")
    check(abs(tree.stats.total_length - sum(node.length for node in nodes)) <= 1e-6,
          "total length stat does not match nodes")
    check(tree.stats.rejected_attempts >= 0,
          "negative rejected attempt count")
    check(tree.stats.truncated_branches >= 0,
          "negative truncated branch count")
    check(re.fullmatch(r"[0-9a-f]{12}", tree.stats.seed_digest) is not None,
          "seed digest is not a 12-character hex string")

    check(tree.root.depth == 0, "root depth is not zero")
    check(tree.root.attach_fraction == 0.0, "root attach fraction is not zero")
    check(tree.root.growth_start == 0.0, "root does not start at zero")
    check(tree.root.taper == config.taper,
          "root taper does not match owning config")

    seen: set[str] = set()
    _validate_node(tree.root, config, None, seen)


def validate_preview(build: PreviewBuild) -> ET.Element:
    config = build.tree.config
    svg_bytes = build.svg.encode("utf-8")
    check(len(svg_bytes) <= 1_500_000,
          f"preview SVG exceeds 1.5 MB: {len(svg_bytes)} bytes")
    check(build.svg == build_preview(config, build.times).svg,
          "preview SVG is not deterministic across builds")

    try:
        root = ET.fromstring(build.svg)
    except ET.ParseError as exc:
        check(False, f"preview SVG is not valid XML: {exc}")
        return ET.Element("invalid")

    check(_local_name(root.tag) == "svg", "preview root is not svg")
    check(root.get("width") == str(build.width),
          "preview width attribute does not match")
    check(root.get("height") == str(build.height),
          "preview height attribute does not match")
    check(root.get("viewBox") == f"0 0 {build.width} {build.height}",
          "preview viewBox does not match")
    check(root.get("role") == "img", "preview is missing role=img")
    check(root.get("data-phase") == "2B", "preview phase marker is missing")
    check(root.get("data-seed") == config.root_seed,
          "preview seed marker does not match")

    children = list(root)
    title = next((child for child in children
                  if _local_name(child.tag) == "title"), None)
    desc = next((child for child in children
                 if _local_name(child.tag) == "desc"), None)
    check(title is not None and bool((title.text or "").strip()),
          "preview has no non-empty title")
    check(desc is not None and bool((desc.text or "").strip()),
          "preview has no non-empty description")

    ids = [element.get("id") for element in root.iter()
           if element.get("id")]
    check(len(ids) == len(set(ids)), "preview contains duplicate ids")
    id_set = set(ids)

    tags = [_local_name(element.tag) for element in root.iter()]
    forbidden = sorted(set(tags) & _FORBIDDEN_TAGS)
    check(not forbidden, f"preview contains forbidden tags: {forbidden}")
    check("animate" not in tags and "animatemotion" not in tags
          and "animatetransform" not in tags and "set" not in tags,
          "still preview contains SMIL animation elements")

    references: set[str] = set()
    unsafe_attributes: list[str] = []
    for element in root.iter():
        for key, value in element.attrib.items():
            local_key = _local_name(key).lower()
            if local_key.startswith("on"):
                unsafe_attributes.append(local_key)
            if local_key in ("href", "xlink:href"):
                lowered = value.strip().lower()
                if lowered.startswith(("http", "//", "data:")):
                    unsafe_attributes.append(local_key)
            references.update(re.findall(r"url\(#([^)]+)\)", value))
    check(not unsafe_attributes,
          f"preview contains unsafe attributes: {unsafe_attributes}")
    check(all(reference in id_set for reference in references),
          f"preview references missing ids: "
          f"{sorted(reference for reference in references if reference not in id_set)}")

    paths = [element for element in root.iter()
             if _local_name(element.tag) == "path"]
    check(bool(paths), "preview contains no paths")
    for index, element in enumerate(paths):
        ok, error = validate_path_data(element.get("d", ""))
        check(ok, f"preview path {index} is invalid: {error}")

    closed = sum(1 for element in paths
                 if element.get("d", "").strip().endswith("Z"))
    open_paths = len(paths) - closed
    expected = sum(len(build.tree.states(time)) for time in build.times)
    check(closed == expected * 2,
          f"preview ribbon count mismatch: {closed} != {expected * 2}")
    check(open_paths == expected,
          f"preview vein count mismatch: {open_paths} != {expected}")

    panels = [element for element in root.iter()
              if element.get("data-growth") is not None]
    check(len(panels) == len(build.times),
          "preview panel count does not match growth states")
    for index, panel in enumerate(panels):
        check(abs(float(panel.get("data-growth", "nan")) - build.times[index]) <= 1e-9,
              f"preview panel {index} growth marker mismatch")
        check(int(panel.get("data-branches", "-1"))
              == len(build.tree.states(build.times[index])),
              f"preview panel {index} branch marker mismatch")

    return root


def main() -> int:
    print("SYMBIOTEX Phase 2B validation")
    print("-" * 48)

    config = preview_config()
    tree = build_tendril_tree(config)
    second_tree = build_tendril_tree(config)
    check(tree.signature() == second_tree.signature(),
          "tree signature is not deterministic across builds")
    check(tree.as_dict() == second_tree.as_dict(),
          "tree dictionary is not deterministic across builds")
    validate_tree(tree, config)

    build = build_preview(config)
    validate_preview(build)

    print(f"  tree: {tree.stats.branches} branches / "
          f"{tree.stats.points} points / depth {tree.stats.max_depth}")
    print(f"  rejected attempts: {tree.stats.rejected_attempts} / "
          f"truncated branches: {tree.stats.truncated_branches}")
    print(f"  preview: {build.width}x{build.height} / "
          f"{len(build.svg.encode('utf-8')) / 1024:.1f} KB")
    print(f"  signature: {tree.signature()}")
    print("-" * 48)

    if FAILURES:
        for failure in FAILURES:
            print(f"FAIL: {failure}")
        print(f"FAIL: {PASSES} checks passed, {len(FAILURES)} failed")
        return 1

    print(f"PASS: {PASSES} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
