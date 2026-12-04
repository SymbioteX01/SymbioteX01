#!/usr/bin/env python3
"""Build every SYMBIOTEX motion asset and the deterministic manifest.

Usage:
    python scripts/animation/build.py
    python scripts/animation/build.py --check
    python scripts/animation/build.py --scene banner-organic
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.animation.scenes import SCENES
from scripts.animation.sigil import build as build_sigil

ROOT = Path(__file__).resolve().parents[2]
MOTION_DIR = ROOT / "assets" / "motion"
SIGIL_PATH = ROOT / "assets" / "logo" / "symbiotex-sigil-still.svg"
MANIFEST_PATH = MOTION_DIR / "manifest.json"
SCHEMA = 1
MAX_SVG_BYTES = 260 * 1024


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _xml_stats(data: bytes) -> dict:
    raw = data.decode("utf-8")
    root = ET.fromstring(raw)
    tags = [element.tag.rsplit("}", 1)[-1].lower() for element in root.iter()]
    return {
        "smil": sum(tag in {"animate", "animatemotion", "animatetransform", "set"}
                    for tag in tags),
        "paths": tags.count("path"),
        "uses": tags.count("use"),
        "ids": len({element.get("id") for element in root.iter()
                    if element.get("id")}),
        "sha256": _sha256(data),
        "bytes": len(data),
    }


def _gif_stats(path: Path) -> dict | None:
    if not path.exists():
        return None
    try:
        from PIL import Image
    except ImportError:  # pragma: no cover - declared build dependency
        return None
    with Image.open(path) as image:
        frames = int(getattr(image, "n_frames", 1))
        durations = []
        for index in range(frames):
            image.seek(index)
            durations.append(int(image.info.get("duration", 0)))
        return {
            "path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "bytes": path.stat().st_size,
            "sha256": _sha256(path.read_bytes()),
            "width": image.width,
            "height": image.height,
            "frames": frames,
            "duration_ms": max(set(durations), key=durations.count) if durations else 0,
            "loop": int(image.info.get("loop", 0)),
        }


def build_scene(key: str) -> tuple[str, str]:
    entry = SCENES[key]
    return entry["animated"](), entry["still"]()


def build_all() -> dict[str, tuple[str, str]]:
    return {key: build_scene(key) for key in SCENES}


def _entry(key: str, animated: str, still: str) -> dict:
    spec = SCENES[key]["spec"]
    animated_bytes = animated.encode("utf-8")
    still_bytes = still.encode("utf-8")
    for name, data in (("animated", animated_bytes), ("still", still_bytes)):
        if len(data) > MAX_SVG_BYTES:
            raise ValueError(f"{spec.key} {name} SVG exceeds 260 KB")
    gif = _gif_stats(MOTION_DIR / spec.gif_name)
    return {
        "title": spec.title,
        "width": spec.width,
        "height": spec.height,
        "duration": spec.duration,
        "fps": spec.fps,
        "frame_count": spec.frame_count,
        "frame_duration_ms": spec.frame_duration_ms,
        "gif_width": spec.gif_width,
        "gif_height": spec.gif_height,
        "seed": spec.seed,
        "freeze_phase": spec.freeze_phase,
        "files": {
            "animated": {
                "path": f"assets/motion/{spec.svg_name}",
                **_xml_stats(animated_bytes),
            },
            "still": {
                "path": f"assets/motion/{spec.still_name}",
                **_xml_stats(still_bytes),
            },
            "gif": gif,
        },
    }


def make_manifest(built: dict[str, tuple[str, str]] | None = None) -> dict:
    built = built or build_all()
    scenes = {key: _entry(key, animated, still)
              for key, (animated, still) in built.items()}
    sigil = build_sigil().encode("utf-8")
    return {
        "schema": SCHEMA,
        "generated_by": "scripts/animation/build.py",
        "engine": "SYMBIOTEX organic motion engine",
        "scenes": scenes,
        "sigil": {
            "path": "assets/logo/symbiotex-sigil-still.svg",
            **_xml_stats(sigil),
        },
    }


def manifest_bytes(manifest: dict) -> bytes:
    return (json.dumps(manifest, indent=2, sort_keys=True,
                       ensure_ascii=False) + "\n").encode("utf-8")


def write_assets(scene_keys: list[str] | None = None,
                 include_sigil: bool = True) -> dict:
    MOTION_DIR.mkdir(parents=True, exist_ok=True)
    keys = scene_keys or list(SCENES)
    built: dict[str, tuple[str, str]] = {}
    for key in keys:
        if key not in SCENES:
            raise KeyError(f"unknown scene: {key}")
        animated, still = build_scene(key)
        built[key] = (animated, still)
        spec = SCENES[key]["spec"]
        (MOTION_DIR / spec.svg_name).write_bytes(animated.encode("utf-8"))
        (MOTION_DIR / spec.still_name).write_bytes(still.encode("utf-8"))
        print(f"  wrote assets/motion/{spec.svg_name} "
              f"({len(animated.encode('utf-8')) / 1024:.1f} KB)")
        print(f"  wrote assets/motion/{spec.still_name} "
              f"({len(still.encode('utf-8')) / 1024:.1f} KB)")
    if include_sigil:
        sigil = build_sigil()
        SIGIL_PATH.parent.mkdir(parents=True, exist_ok=True)
        SIGIL_PATH.write_bytes(sigil.encode("utf-8"))
        print(f"  wrote assets/logo/symbiotex-sigil-still.svg "
              f"({len(sigil.encode('utf-8')) / 1024:.1f} KB)")
    # The manifest describes every scene, even when only one was rebuilt.
    manifest = make_manifest()
    MANIFEST_PATH.write_bytes(manifest_bytes(manifest))
    print(f"  wrote assets/motion/manifest.json ({MANIFEST_PATH.stat().st_size} bytes)")
    return manifest


def check_assets() -> list[str]:
    problems: list[str] = []
    built = build_all()
    for key, (animated, still) in built.items():
        spec = SCENES[key]["spec"]
        for label, text, path in (
            ("animated", animated, MOTION_DIR / spec.svg_name),
            ("still", still, MOTION_DIR / spec.still_name),
        ):
            data = text.encode("utf-8")
            if not path.exists():
                problems.append(f"missing {path.relative_to(ROOT)}")
            elif path.read_bytes() != data:
                problems.append(f"out of date: {path.relative_to(ROOT)}")
    sigil = build_sigil().encode("utf-8")
    if not SIGIL_PATH.exists():
        problems.append(f"missing {SIGIL_PATH.relative_to(ROOT)}")
    elif SIGIL_PATH.read_bytes() != sigil:
        problems.append(f"out of date: {SIGIL_PATH.relative_to(ROOT)}")
    expected = manifest_bytes(make_manifest(built))
    if not MANIFEST_PATH.exists():
        problems.append("missing assets/motion/manifest.json")
    elif MANIFEST_PATH.read_bytes() != expected:
        problems.append("out of date: assets/motion/manifest.json")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="verify committed assets are byte-identical")
    parser.add_argument("--scene", action="append", choices=sorted(SCENES),
                        help="build only the named scene (repeatable)")
    parser.add_argument("--skip-sigil", action="store_true")
    args = parser.parse_args(argv)

    print("SYMBIOTEX motion build")
    print("-" * 48)
    if args.check:
        problems = check_assets()
        for problem in problems:
            print(f"FAIL: {problem}")
        if problems:
            print(f"FAIL: {len(problems)} asset(s) out of date")
            return 1
        print(f"PASS: {len(SCENES)} scenes, sigil and manifest are up to date")
        return 0
    manifest = write_assets(args.scene, not args.skip_sigil)
    total = sum(
        entry["files"]["animated"]["bytes"] + entry["files"]["still"]["bytes"]
        for entry in manifest["scenes"].values()
    )
    print("-" * 48)
    print(f"PASS: {len(manifest['scenes'])} scenes / "
          f"{total / 1024:.1f} KB SVG / manifest {SCHEMA}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
