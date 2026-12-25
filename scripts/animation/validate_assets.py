#!/usr/bin/env python3
"""Validate every rendered SYMBIOTEX motion asset.

This is an independent gate, not a unit test. It parses all seven SVGs, checks
the no-JavaScript / no-external-reference contract, verifies that stills contain
zero SMIL, inspects GIF timing and palette metadata, recomputes the manifest
hashes and confirms that the engine is byte-deterministic.

Usage:
    python scripts/animation/validate_assets.py
    python scripts/animation/validate_assets.py --skip-determinism
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.animation import build as builder
from scripts.animation.scenes import SCENES

ROOT = Path(__file__).resolve().parents[2]
MOTION_DIR = ROOT / "assets" / "motion"
SIGIL = ROOT / "assets" / "logo" / "symbiotex-sigil-still.svg"
PHASE1_SIGIL = ROOT / "assets" / "logo" / "symbiotex-sigil-static.svg"
README = ROOT / "README.md"
MAX_SVG_BYTES = 260 * 1024
MAX_MOTION_SVG_TOTAL = 600 * 1024
MAX_GIF_BYTES = 8 * 1024 * 1024
SMIL_TAGS = {"animate", "animatemotion", "animatetransform", "set"}
FORBIDDEN_TAGS = {
    "script", "foreignobject", "iframe", "image", "audio", "video",
    "canvas", "object", "embed",
}
_COMMAND_RE = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)")
_NUMBER_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_ARITY = {
    "M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4,
    "Q": 4, "T": 2, "A": 7, "Z": 0,
}

PASSES = 0
FAILURES: list[str] = []


def check(condition: bool, message: str) -> bool:
    global PASSES
    if condition:
        PASSES += 1
        return True
    FAILURES.append(message)
    return False


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def valid_path_data(d: str) -> tuple[bool, str]:
    """Check the full SVG path grammar, including relative commands."""
    if not d or not d.strip():
        return False, "empty path"
    text = d.strip()
    if text[0] not in "Mm":
        return False, "path does not start with moveto"
    if "nan" in text.lower() or "inf" in text.lower():
        return False, "non-finite token"
    position = 0
    for match in _COMMAND_RE.finditer(text):
        if text[position:match.start()].strip(" ,\t\r\n"):
            return False, "unexpected characters between commands"
        command = match.group(1)
        numbers = [_NUMBER_RE.fullmatch(raw) for raw in
                   re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?",
                              match.group(2))]
        if any(number is None for number in numbers):
            return False, f"invalid number near {command}"
        values = [float(number.group(0)) for number in numbers if number]
        if any(not math.isfinite(value) for value in values):
            return False, "non-finite coordinate"
        if command in "Zz":
            if values:
                return False, "closepath carries coordinates"
        else:
            arity = _ARITY[command.upper()]
            if not values or len(values) % arity:
                return False, f"wrong coordinate count for {command}"
        position = match.end()
    if text[position:].strip(" ,\t\r\n"):
        return False, "trailing characters"
    return True, ""


def _smil_count(root: ET.Element) -> int:
    return sum(1 for element in root.iter() if _local_name(element.tag) in SMIL_TAGS)


def validate_svg(path: Path, rel: str, *, animated: bool,
                 width: int, height: int) -> None:
    check(path.exists(), f"missing SVG: {rel}")
    if not path.exists():
        return
    data = path.read_bytes()
    check(len(data) <= MAX_SVG_BYTES,
          f"SVG exceeds {MAX_SVG_BYTES // 1024} KB: {rel}")
    raw = data.decode("utf-8")
    lowered = raw.lower()
    for token in ("<script", "<foreignobject", "<iframe", "<image",
                  "@font-face", "@import", "data:image", "url(http",
                  "url(data:", "animation:", "@keyframes"):
        check(token not in lowered, f"forbidden token {token!r} in {rel}")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        check(False, f"invalid XML in {rel}: {exc}")
        return

    check(_local_name(root.tag) == "svg", f"root element is not svg: {rel}")
    check(root.get("width") == str(width) and root.get("height") == str(height),
          f"unexpected width/height in {rel}: {root.get('width')}x{root.get('height')}")
    check(root.get("viewBox") == f"0 0 {width} {height}",
          f"unexpected viewBox in {rel}: {root.get('viewBox')}")
    children = {_local_name(child.tag) for child in root}
    check("title" in children, f"SVG has no <title>: {rel}")
    check("desc" in children, f"SVG has no <desc>: {rel}")
    check(root.get("role") == "img", f"SVG is missing role=img: {rel}")

    ids: list[str] = []
    references: list[tuple[str, str]] = []
    for element in root.iter():
        name = _local_name(element.tag)
        check(name not in FORBIDDEN_TAGS, f"disallowed <{name}> in {rel}")
        identifier = element.get("id")
        if identifier:
            ids.append(identifier)
        for attr, value in element.attrib.items():
            attr_name = _local_name(attr)
            if attr_name.startswith("on"):
                check(False, f"event handler {attr_name}= in {rel}")
            if attr_name == "href":
                check(value.startswith("#"), f"external href in {rel}: {value[:80]}")
                if value.startswith("#"):
                    references.append((value[1:], rel))
            for match in re.finditer(r"url\(#([^)]+)\)", value):
                references.append((match.group(1), rel))
        if name in SMIL_TAGS:
            check(bool(element.get("dur") or element.get("begin")),
                  f"SMIL animation without timing in {rel}")
            if name == "animate":
                check(bool(element.get("attributeName")),
                      f"animate element without attributeName in {rel}")
        if name == "path":
            ok, reason = valid_path_data(element.get("d", ""))
            check(ok, f"invalid path data in {rel}: {reason}")

    check(len(ids) == len(set(ids)), f"duplicate id in {rel}")
    known = set(ids)
    for target, source in references:
        check(target in known, f"unresolved reference #{target} in {source}")

    count = _smil_count(root)
    if animated:
        check(count > 0, f"animated SVG contains no SMIL: {rel}")
    else:
        check(count == 0, f"still SVG contains {count} SMIL element(s): {rel}")


def _gif_color_tables(data: bytes) -> tuple[bool, int]:
    """Return (has_global_table, local_table_count) without decoding pixels."""
    if data[:6] not in (b"GIF87a", b"GIF89a") or len(data) < 13:
        return False, 0
    packed = data[10]
    global_table = bool(packed & 0x80)
    table_size = 2 ** ((packed & 0x07) + 1) if global_table else 0
    position = 13 + table_size * 3
    local_tables = 0
    while position < len(data):
        marker = data[position]
        if marker == 0x21:  # extension
            position += 2
            while position < len(data):
                size = data[position]
                position += 1
                if size == 0:
                    break
                position += size
        elif marker == 0x2C:  # image descriptor
            if position + 10 > len(data):
                break
            image_packed = data[position + 9]
            if image_packed & 0x80:
                local_tables += 1
            position += 10
            if image_packed & 0x80:
                position += 3 * (2 ** ((image_packed & 0x07) + 1))
            position += 1  # LZW minimum code size
            while position < len(data):
                size = data[position]
                position += 1
                if size == 0:
                    break
                position += size
        elif marker == 0x3B:  # trailer
            break
        else:
            break
    return global_table, local_tables


def validate_gif(spec) -> None:
    path = MOTION_DIR / spec.gif_name
    rel = f"assets/motion/{spec.gif_name}"
    check(path.exists(), f"missing GIF: {rel}")
    if not path.exists():
        return
    data = path.read_bytes()
    check(data[:6] in (b"GIF87a", b"GIF89a"), f"not a GIF: {rel}")
    check(len(data) <= MAX_GIF_BYTES,
          f"GIF exceeds {MAX_GIF_BYTES // 1024 // 1024} MB: {rel}")
    global_table, local_tables = _gif_color_tables(data)
    check(global_table, f"GIF has no global colour table: {rel}")
    check(local_tables == 0,
          f"GIF has {local_tables} local colour table(s); "
          f"the engine promises one global palette: {rel}")
    with Image.open(path) as image:
        check(image.width == spec.gif_width and image.height == spec.gif_height,
              f"GIF dimensions are {image.width}x{image.height}, "
              f"expected {spec.gif_width}x{spec.gif_height}: {rel}")
        check(image.format == "GIF", f"unexpected raster format for {rel}")
        check(image.mode == "P" and image.palette is not None,
              f"GIF is not paletted: {rel}")
        frames = int(getattr(image, "n_frames", 1))
        check(frames == spec.frame_count,
              f"GIF has {frames} frames, expected {spec.frame_count}: {rel}")
        check(image.info.get("loop") == 0, f"GIF does not loop forever: {rel}")
        durations = []
        frame_hashes = []
        for index in range(frames):
            image.seek(index)
            durations.append(int(image.info.get("duration", 0)))
            frame_hashes.append(hashlib.sha256(image.tobytes()).hexdigest())
        check(set(durations) == {spec.frame_duration_ms},
              f"GIF frame durations are {sorted(set(durations))}, "
              f"expected {spec.frame_duration_ms} ms: {rel}")
        check(len(set(frame_hashes)) > 1, f"GIF frames are all identical: {rel}")


def validate_manifest(manifest: dict) -> None:
    check(manifest.get("schema") == builder.SCHEMA, "manifest schema mismatch")
    check(set(manifest.get("scenes", {})) == set(SCENES),
          "manifest scene keys do not match the registry")
    for key, spec in ((key, entry["spec"]) for key, entry in SCENES.items()):
        entry = manifest.get("scenes", {}).get(key, {})
        check(entry.get("title") == spec.title, f"manifest title mismatch: {key}")
        for field in ("width", "height", "duration", "fps", "frame_count",
                      "frame_duration_ms", "gif_width", "gif_height", "seed",
                      "freeze_phase"):
            check(entry.get(field) == getattr(spec, field),
                  f"manifest {field} mismatch for {key}")
        for variant, path in (("animated", MOTION_DIR / spec.svg_name),
                              ("still", MOTION_DIR / spec.still_name)):
            recorded = entry.get("files", {}).get(variant, {})
            check(recorded.get("path") == f"assets/motion/{path.name}",
                  f"manifest path mismatch for {key} {variant}")
            if path.exists():
                data = path.read_bytes()
                check(recorded.get("bytes") == len(data),
                      f"manifest byte count mismatch for {key} {variant}")
                check(recorded.get("sha256") == _sha256(data),
                      f"manifest hash mismatch for {key} {variant}")
        gif_path = MOTION_DIR / spec.gif_name
        recorded_gif = entry.get("files", {}).get("gif") or {}
        if gif_path.exists():
            with Image.open(gif_path) as image:
                check(recorded_gif.get("width") == image.width and
                      recorded_gif.get("height") == image.height,
                      f"manifest GIF dimensions mismatch for {key}")
                check(recorded_gif.get("frames") == image.n_frames,
                      f"manifest GIF frame count mismatch for {key}")
                check(recorded_gif.get("duration_ms") == spec.frame_duration_ms,
                      f"manifest GIF duration mismatch for {key}")
                check(recorded_gif.get("loop") == 0,
                      f"manifest GIF loop mismatch for {key}")
            check(recorded_gif.get("bytes") == gif_path.stat().st_size,
                  f"manifest GIF size mismatch for {key}")
            check(recorded_gif.get("sha256") == _sha256(gif_path.read_bytes()),
                  f"manifest GIF hash mismatch for {key}")

    recorded_sigil = manifest.get("sigil", {})
    check(recorded_sigil.get("path") == "assets/logo/symbiotex-sigil-still.svg",
          "manifest sigil path mismatch")
    if SIGIL.exists():
        data = SIGIL.read_bytes()
        check(recorded_sigil.get("bytes") == len(data), "manifest sigil size mismatch")
        check(recorded_sigil.get("sha256") == _sha256(data), "manifest sigil hash mismatch")
        check(recorded_sigil.get("smil") == 0, "manifest sigil is not static")


def validate_readme() -> None:
    check(README.exists(), "README.md is missing")
    if not README.exists():
        return
    text = README.read_text(encoding="utf-8")
    hero_animated = ROOT / "assets" / "hero" / "hero-beyond-the-wall.webp"
    hero_still = ROOT / "assets" / "hero" / "hero-still.webp"
    check("assets/hero/hero-beyond-the-wall.webp" in text,
          "README does not embed the flagship Night's Watch hero")
    check("assets/hero/hero-still.webp" in text,
          "README does not provide the reduced-motion hero")
    check('media="(prefers-reduced-motion: reduce)"' in text,
          "README hero has no reduced-motion source")
    check(hero_animated.exists(), "flagship hero WebP is missing")
    if hero_animated.exists():
        data = hero_animated.read_bytes()
        check(data[:4] == b"RIFF" and data[8:12] == b"WEBP" and b"ANIM" in data[:64],
              "flagship hero WebP is not animated")
    check(hero_still.exists(), "reduced-motion hero WebP is missing")
    if hero_still.exists():
        with Image.open(hero_still) as still_img:
            check(getattr(still_img, "n_frames", 1) == 1,
                  "reduced-motion hero WebP must be a single static frame")
    check("docs/asset-attribution.md" in text,
          "README does not link docs/asset-attribution.md")
    check((ROOT / "docs" / "MOTION.md").exists(),
          "legacy motion documentation docs/MOTION.md is missing")
    # Legacy non-flagship motion scenes must stay preserved, not embedded in README.
    for scene in ("tendril-growth", "neural-network"):
        check(f'<img src="assets/motion/{scene}.svg"' not in text,
              f"README embeds non-flagship scene: {scene}")


def validate_compatibility() -> None:
    check(PHASE1_SIGIL.exists(), "Phase 1 sigil fallback is missing")
    check(PHASE1_SIGIL != SIGIL, "new sigil overwrote the Phase 1 sigil path")
    if PHASE1_SIGIL.exists():
        check(PHASE1_SIGIL.read_bytes() != SIGIL.read_bytes(),
              "new sigil is byte-identical to the Phase 1 sigil")
    for rel in ("assets/banner/hero.svg", "assets/animations/neural-field.svg",
                "assets/animations/signature.svg", "assets/graphics/divider.svg"):
        check((ROOT / rel).exists(), f"Phase 1 asset is missing: {rel}")


def validate_determinism() -> None:
    for key, entry in SCENES.items():
        first_animated = entry["animated"]()
        second_animated = entry["animated"]()
        first_still = entry["still"]()
        second_still = entry["still"]()
        check(first_animated == second_animated,
              f"animated scene is not deterministic: {key}")
        check(first_still == second_still, f"still scene is not deterministic: {key}")
    from scripts.animation.sigil import build as build_sigil
    check(build_sigil() == build_sigil(), "sigil build is not deterministic")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-determinism", action="store_true",
                        help="skip the in-memory double-build check")
    args = parser.parse_args(argv)

    print("SYMBIOTEX motion asset validation")
    print("-" * 48)
    for key, entry in SCENES.items():
        spec = entry["spec"]
        validate_svg(MOTION_DIR / spec.svg_name,
                     f"assets/motion/{spec.svg_name}",
                     animated=True, width=spec.width, height=spec.height)
        validate_svg(MOTION_DIR / spec.still_name,
                     f"assets/motion/{spec.still_name}",
                     animated=False, width=spec.width, height=spec.height)
        validate_gif(spec)
    validate_svg(SIGIL, "assets/logo/symbiotex-sigil-still.svg",
                 animated=False, width=900, height=900)

    total = sum((MOTION_DIR / name).stat().st_size
                for name in [*[entry["spec"].svg_name for entry in SCENES.values()],
                             *[entry["spec"].still_name for entry in SCENES.values()]]
                if (MOTION_DIR / name).exists())
    check(total <= MAX_MOTION_SVG_TOTAL,
          f"motion SVG total is {total / 1024:.0f} KB, "
          f"over {MAX_MOTION_SVG_TOTAL // 1024} KB")

    manifest_path = MOTION_DIR / "manifest.json"
    check(manifest_path.exists(), "assets/motion/manifest.json is missing")
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            check(False, f"manifest JSON is invalid: {exc}")
        else:
            validate_manifest(manifest)
            expected = builder.manifest_bytes(builder.make_manifest())
            check(manifest_path.read_bytes() == expected,
                  "manifest is not reproducible from the engine")

    validate_readme()
    validate_compatibility()
    if not args.skip_determinism:
        validate_determinism()

    print("-" * 48)
    print(f"  motion SVG payload: {total / 1024:.1f} KB")
    for spec in (entry["spec"] for entry in SCENES.values()):
        gif = MOTION_DIR / spec.gif_name
        if gif.exists():
            print(f"  {spec.gif_name}: {gif.stat().st_size / 1024:.0f} KB")
    if FAILURES:
        print(f"FAILED: {len(FAILURES)} issue(s)")
        for message in FAILURES:
            print(f"  - {message}")
        return 1
    print(f"PASS: {PASSES} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
