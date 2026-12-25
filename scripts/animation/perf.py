#!/usr/bin/env python3
"""Report the size and build-cost profile of the motion system.

No wall-clock values are baked into any asset. This script only measures the
build-time compiler and the checked-in payload so the report can cite real
numbers instead of estimates.

Usage:
    python scripts/animation/perf.py
    python scripts/animation/perf.py --json
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import statistics
import sys
import time
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.animation import build as builder
from scripts.animation.scenes import SCENES

ROOT = Path(__file__).resolve().parents[2]
MOTION_DIR = ROOT / "assets" / "motion"
README = ROOT / "README.md"
# Night's Watch README embeds 14 looping animated WebPs, 1 static hero WebP, and 12 SVGs.
MAX_README_PAYLOAD = 14 * 1024 * 1024


def readme_payload() -> int:
    text = README.read_text(encoding="utf-8")
    referenced: set[str] = set()
    for tag in re.findall(r"<img\b[^>]*>", text, re.I | re.S):
        match = re.search(r'\bsrc\s*=\s*"([^"]+)"', tag, re.I)
        if match and not re.match(r"^(?:https?:)?//|^data:", match.group(1), re.I):
            rel = re.sub(r"^(?:\./)+", "", match.group(1).split("#")[0].split("?")[0])
            referenced.add(rel)
    for tag in re.findall(r"<source\b[^>]*>", text, re.I | re.S):
        match = re.search(r'\bsrcset\s*=\s*"([^"]+)"', tag, re.I)
        if match and not re.match(r"^(?:https?:)?//|^data:", match.group(1), re.I):
            rel = re.sub(
                r"^(?:\./)+", "",
                match.group(1).split()[0].split(",")[0].split("#")[0].split("?")[0],
            )
            referenced.add(rel)
    return sum((ROOT / rel).stat().st_size for rel in referenced
               if (ROOT / rel).exists())


def build_timing(repeats: int = 3) -> dict:
    timings = {}
    for key, entry in SCENES.items():
        samples = []
        for _ in range(repeats):
            start = time.perf_counter()
            entry["animated"]()
            entry["still"]()
            samples.append(time.perf_counter() - start)
        timings[key] = {
            "runs": repeats,
            "min_ms": round(min(samples) * 1000, 1),
            "median_ms": round(statistics.median(samples) * 1000, 1),
            "max_ms": round(max(samples) * 1000, 1),
        }
    start = time.perf_counter()
    builder.make_manifest()
    timings["manifest"] = {
        "runs": 1,
        "min_ms": round((time.perf_counter() - start) * 1000, 1),
    }
    timings["manifest"]["median_ms"] = timings["manifest"]["min_ms"]
    return timings


def profile() -> dict:
    scenes = {}
    total_svg = 0
    total_gif = 0
    for key, entry in SCENES.items():
        spec = entry["spec"]
        files = {}
        for variant, name in (("animated", spec.svg_name), ("still", spec.still_name)):
            path = MOTION_DIR / name
            if path.exists():
                data = path.read_bytes()
                total_svg += len(data)
                files[variant] = {
                    "bytes": len(data),
                    "gzip_bytes": len(gzip.compress(data, 9)),
                    "kb": round(len(data) / 1024, 1),
                }
        gif = MOTION_DIR / spec.gif_name
        if gif.exists():
            total_gif += gif.stat().st_size
            files["gif"] = {
                "bytes": gif.stat().st_size,
                "kb": round(gif.stat().st_size / 1024, 1),
                "frames": spec.frame_count,
                "duration_s": spec.loop_duration,
            }
        scenes[key] = files
    sigil = ROOT / "assets" / "logo" / "symbiotex-sigil-still.svg"
    payload = readme_payload()
    return {
        "scenes": scenes,
        "totals": {
            "svg_bytes": total_svg,
            "svg_kb": round(total_svg / 1024, 1),
            "gif_bytes": total_gif,
            "gif_kb": round(total_gif / 1024, 1),
            "sigil_bytes": sigil.stat().st_size if sigil.exists() else 0,
            "readme_payload_bytes": payload,
            "readme_payload_kb": round(payload / 1024, 1),
            "readme_budget_kb": MAX_README_PAYLOAD // 1024,
        },
        "timings": build_timing(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args(argv)
    data = profile()
    if args.json:
        print(json.dumps(data, indent=2, sort_keys=True))
        return 0

    print("SYMBIOTEX motion performance")
    print("-" * 48)
    for key, files in data["scenes"].items():
        print(f"  {key}")
        for variant, stats in files.items():
            if "gzip_bytes" in stats:
                print(f"    {variant:<8} {stats['kb']:>6.1f} KB "
                      f"({stats['gzip_bytes'] / 1024:.1f} KB gzip)")
            else:
                print(f"    {variant:<8} {stats['kb']:>6.1f} KB "
                      f"({stats['frames']} frames / {stats['duration_s']:.2f} s)")
    totals = data["totals"]
    print(f"  SVG total       {totals['svg_kb']:>6.1f} KB")
    print(f"  GIF total       {totals['gif_kb']:>6.1f} KB")
    print(f"  README payload  {totals['readme_payload_kb']:>6.1f} KB "
          f"/ {totals['readme_budget_kb']} KB budget")
    print("  build timings (median, in-memory)")
    for key, timing in data["timings"].items():
        print(f"    {key:<16} {timing['median_ms']:>7.1f} ms")
    if totals["readme_payload_bytes"] > MAX_README_PAYLOAD:
        print("FAIL: README payload exceeds budget")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
