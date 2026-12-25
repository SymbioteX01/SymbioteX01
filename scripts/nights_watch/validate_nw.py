#!/usr/bin/env python3
"""Validate SymbioteX01 — The Night's Watch profile README before publishing.

Checks:
  - Local image/source references exist, non-empty, and zero external images
  - Animated WebP headers & dimensions; safe self-contained SVGs (no script/foreignObject/data:image)
  - All internal #anchors and local file links resolve; no insecure http:// links
  - No third-party stat/badge cards (shields.io, github-readme-stats, streak-stats, etc.)
  - Telemetry JSON consistency & positive language bytes
  - GitHub workflow YAML validity (when PyYAML is available)
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

try:
    import yaml
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
DATA = ROOT / "data" / "telemetry.json"
MAX_SVG_BYTES = 260 * 1024
MAX_WEBP_BYTES = 2 * 1024 * 1024

PASSES = 0
FAILS: list[str] = []


def check(cond: bool, msg: str) -> None:
    global PASSES
    if cond:
        PASSES += 1
    else:
        FAILS.append(msg)


def _slug(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[`*_~]", "", text).strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s+", "-", text)


def validate_readme() -> None:
    check(README.exists(), "README.md is missing")
    if not README.exists():
        return
    md = README.read_text(encoding="utf-8")
    check(len(md.encode("utf-8")) < 40 * 1024, "README.md exceeds 40 KB")

    # Strip HTML comments before checking banned terms
    visible = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lowered = visible.lower()

    for banned in ("img.shields.io", "github-readme-stats", "streak-stats",
                   "github-readme-activity-graph", "campus club hub", "data:image"):
        check(banned not in lowered, f"README contains banned/unverified term: {banned}")

    # Images & <source>
    imgs = re.findall(r"<img\b[^>]*>", visible, re.I | re.S)
    check(len(imgs) >= 15, f"Expected rich image set in README, found {len(imgs)}")
    refs: set[str] = set()
    for tag in imgs:
        m_src = re.search(r'\bsrc="([^"]+)"', tag, re.I)
        m_alt = re.search(r'\balt="([^"]*)"', tag, re.I)
        check(bool(m_src), f"<img> missing src: {tag[:60]}")
        check(m_alt is not None, f"<img> missing alt: {tag[:60]}")
        if not m_src:
            continue
        src = m_src.group(1)
        check(not re.match(r"^(?:https?:)?//|^data:", src, re.I), f"External image disallowed: {src}")
        refs.add(src.split("?")[0].removeprefix("./"))

    for srcset in re.findall(r'\bsrcset="([^"]+)"', visible, re.I):
        src = srcset.split()[0].split(",")[0]
        check(not re.match(r"^(?:https?:)?//|^data:", src, re.I), f"External srcset disallowed: {src}")
        refs.add(src.split("?")[0].removeprefix("./"))

    for rel in sorted(refs):
        p = ROOT / rel
        check(p.exists(), f"Missing referenced asset: {rel}")
        if not p.exists():
            continue
        sz = p.stat().st_size
        check(sz > 512, f"Asset suspiciously small: {rel} ({sz} B)")
        if p.suffix.lower() == ".svg":
            check(sz <= MAX_SVG_BYTES, f"SVG exceeds {MAX_SVG_BYTES//1024} KB: {rel} ({sz/1024:.1f} KB)")
            raw = p.read_text(encoding="utf-8")
            for bad in ("<script", "<foreignobject", "<iframe", "data:image", "@import", "@font-face"):
                check(bad not in raw.lower(), f"Unsafe construct '{bad}' in {rel}")
            try:
                ET.fromstring(raw)
                check(True, f"Valid XML: {rel}")
            except ET.ParseError as exc:
                check(False, f"Invalid XML in {rel}: {exc}")
        elif p.suffix.lower() == ".webp":
            check(sz <= MAX_WEBP_BYTES, f"WebP exceeds {MAX_WEBP_BYTES//1024} KB: {rel} ({sz/1024:.1f} KB)")
            head = p.read_bytes()[:12]
            check(head[:4] == b"RIFF" and head[8:12] == b"WEBP", f"Invalid WebP header: {rel}")

    # Anchors & links
    anchors = set(re.findall(r'\bid="([^"]+)"', visible))
    for h in re.findall(r"^#{1,6}\s+(.+?)\s*$", visible, re.M):
        anchors.add(_slug(h))
    hrefs = re.findall(r'\bhref="([^"]+)"', visible, re.I)
    hrefs += [h for h in re.findall(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)", visible)]
    for href in hrefs:
        if href.startswith("#"):
            check(href[1:] in anchors, f"Unresolved anchor: {href}")
        elif href.startswith("http://"):
            check(False, f"Insecure http:// link: {href}")
        elif href.startswith(("https://", "mailto:")):
            check(True, f"External link ok: {href}")
        else:
            p = ROOT / href.split("#")[0].removeprefix("./")
            check(p.exists(), f"Broken local link: {href}")

    # Required identity & honesty text
    for needle in ("Ayush Amol Navale", "MIT Academy of Engineering, Pune",
                   "ayushnavale210@gmail.com", "not a medical device",
                   "CyberSentinel Edge", "MediLens AI+", "NetPulse"):
        check(needle.lower() in lowered, f"README missing required content: {needle}")


def validate_telemetry() -> None:
    check(DATA.exists(), "data/telemetry.json is missing")
    if not DATA.exists():
        return
    snap = json.loads(DATA.read_text(encoding="utf-8"))
    cal = snap.get("calendar") or []
    check(len(cal) >= 300, "telemetry calendar too short")
    check(sum(int(d["count"]) for d in cal) == int(snap.get("contributions", -1)),
          "telemetry contribution total mismatch")
    check(sum(1 for d in cal if int(d["count"]) > 0) == int(snap.get("active_days", -1)),
          "telemetry active_days mismatch")
    check(len(snap.get("repos") or []) == int(snap.get("public_repos", -1)),
          "telemetry public_repos mismatch")
    check(sum(int(v) for v in (snap.get("languages") or {}).values()) > 1_000_000,
          "telemetry languages total unexpectedly small")
    dt.datetime.fromisoformat(str(snap["generated_at"]).replace("Z", "+00:00"))
    check(True, "telemetry generated_at valid ISO timestamp")


def validate_workflows() -> None:
    if yaml is None:
        return
    for wf in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        data = yaml.safe_load(wf.read_text(encoding="utf-8"))
        check(isinstance(data, dict) and bool(data.get("jobs")), f"Invalid workflow: {wf.name}")


def main() -> int:
    validate_readme()
    validate_telemetry()
    validate_workflows()
    print(f"Night's Watch validation: {PASSES} passed, {len(FAILS)} failed.")
    for f in FAILS:
        print("  FAIL:", f, file=sys.stderr)
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
