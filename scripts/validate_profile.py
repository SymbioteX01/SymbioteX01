#!/usr/bin/env python3
"""Validate the SYMBIOTEX profile before publishing.

Checks the README, local assets, SVG safety, telemetry arithmetic, workflows,
docs and file budgets. No network access is required.

Usage:
    python scripts/validate_profile.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

try:
    import yaml
except ImportError:  # pragma: no cover - dependency is declared for CI
    yaml = None

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
ASSETS = ROOT / "assets"

MAX_README = 32 * 1024
MAX_SVG = 260 * 1024
MAX_WEBP = 2 * 1024 * 1024
# Night's Watch README embeds 14 looping animated WebPs, 1 static hero WebP, and 12 SVGs.
MAX_REFERENCED_TOTAL = 14 * 1024 * 1024
MAX_GIF = 2 * 1024 * 1024
MAX_MOTION_SVG_TOTAL = 600 * 1024

PASSES = 0
FAILURES: list[str] = []
WARNINGS: list[str] = []


def check(condition: bool, message: str) -> bool:
    global PASSES
    if condition:
        PASSES += 1
        return True
    FAILURES.append(message)
    return False


def warn(message: str) -> None:
    WARNINGS.append(message)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# README parsing
# ---------------------------------------------------------------------------

def _attrs(tag: str) -> dict[str, str]:
    found = {}
    for name, value in re.findall(r"([:\w-]+)\s*=\s*\"([^\"]*)\"", tag):
        found[name.lower()] = value
    return found


def _slug(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[`*_~]", "", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s+", "-", text)


def _local_path(url: str) -> str | None:
    parsed = urlparse(url)
    if parsed.scheme or parsed.netloc:
        return None
    if url.startswith("#") or url.startswith("//"):
        return None
    value = url.split("#", 1)[0].split("?", 1)[0]
    if not value:
        return None
    while value.startswith("./"):
        value = value[2:]
    return value


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _gif_metadata(path: Path) -> dict | None:
    """Parse GIF dimensions, frame timing and colour-table layout."""
    data = path.read_bytes()
    if data[:6] not in (b"GIF87a", b"GIF89a") or len(data) < 13:
        return None
    width, height = struct.unpack("<HH", data[6:10])
    packed = data[10]
    global_table = bool(packed & 0x80)
    table_size = 2 ** ((packed & 0x07) + 1) if global_table else 0
    position = 13 + table_size * 3
    frames = 0
    delays: list[int] = []
    local_tables = 0
    loop = None
    while position < len(data):
        marker = data[position]
        if marker == 0x21:  # extension
            label = data[position + 1]
            position += 2
            blocks = []
            while position < len(data):
                size = data[position]
                position += 1
                if size == 0:
                    break
                blocks.append(data[position:position + size])
                position += size
            if label == 0xF9 and blocks and len(blocks[0]) == 4:
                delays.append(struct.unpack("<H", blocks[0][1:3])[0])
            elif (label == 0xFF and len(blocks) > 1
                  and blocks[0].startswith(b"NETSCAPE2.0")
                  and blocks[1][:1] == b"\x01" and len(blocks[1]) >= 3):
                loop = struct.unpack("<H", blocks[1][1:3])[0]
        elif marker == 0x2C:  # image descriptor
            if position + 10 > len(data):
                return None
            frames += 1
            image_packed = data[position + 9]
            position += 10
            if image_packed & 0x80:
                local_tables += 1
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
            return None
    return {
        "width": width,
        "height": height,
        "frames": frames,
        "delays": delays,
        "loop": loop,
        "global_table": global_table,
        "local_tables": local_tables,
    }


def _image_size(path: Path) -> tuple[int, int] | None:
    if path.suffix.lower() == ".png":
        head = path.read_bytes()[:24]
        if head[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        return struct.unpack(">II", head[16:24])
    if path.suffix.lower() == ".gif":
        head = path.read_bytes()[:10]
        if head[:6] not in (b"GIF87a", b"GIF89a"):
            return None
        return struct.unpack("<HH", head[6:10])
    return None


def validate_readme() -> set[str]:
    check(README.exists(), "README.md is missing")
    if not README.exists():
        return set()
    text = read_text(README)
    check(len(text.encode("utf-8")) < MAX_README, f"README.md exceeds {MAX_README // 1024} KB")

    # --- local images -----------------------------------------------------
    referenced: set[str] = set()
    image_tags = re.findall(r"<img\b[^>]*>", text, re.I | re.S)
    check(bool(image_tags), "README.md has no <img> assets")

    for tag in image_tags:
        attrs = _attrs(tag)
        src = attrs.get("src", "")
        alt = attrs.get("alt")
        check(bool(src), f"<img> without src: {tag[:80]}")
        check(alt is not None, f"<img> without alt: {src or tag[:60]}")
        if alt is not None and alt.strip() == "":
            check("divider" in src, f"empty alt is only allowed on the decorative divider: {src}")
        elif alt is not None:
            check(len(alt.strip()) >= 12, f"alt text too short to describe the image: {src}")
        if not src:
            continue
        check(not re.match(r"^(?:https?:)?//|^data:", src, re.I),
              f"README image must be local, found: {src}")
        if src.startswith(("http://", "https://", "//", "data:")):
            continue
        path = _local_path(src)
        if path:
            referenced.add(path)
            target = ROOT / path
            check(target.exists(), f"README image does not exist: {src}")
            if target.exists():
                check(target.stat().st_size > 512, f"README image is suspiciously small: {src}")
                check(target.stat().st_size <= MAX_SVG or target.suffix.lower() != ".svg",
                      f"SVG asset exceeds {MAX_SVG // 1024} KB: {src}")
                check(target.stat().st_size <= MAX_WEBP or target.suffix.lower() != ".webp",
                      f"WebP asset exceeds {MAX_WEBP // 1024} KB: {src}")

    for tag in re.findall(r"<source\b[^>]*>", text, re.I | re.S):
        attrs = _attrs(tag)
        srcset = attrs.get("srcset", "")
        if not srcset:
            check(False, "<source> without srcset")
            continue
        src = srcset.split()[0].split(",")[0]
        check(not re.match(r"^(?:https?:)?//|^data:", src, re.I),
              f"README source must be local, found: {src}")
        if src.startswith(("http://", "https://", "//", "data:")):
            continue
        path = _local_path(src)
        if path:
            referenced.add(path)
            check((ROOT / path).exists(), f"README source does not exist: {src}")

    for alt, src in re.findall(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text):
        check(not re.match(r"^(?:https?:)?//|^data:", src, re.I),
              f"README markdown image must be local: {src}")
        if src.startswith(("http://", "https://", "//", "data:")):
            continue
        path = _local_path(src)
        if path:
            referenced.add(path)
            check((ROOT / path).exists(), f"README markdown image does not exist: {src}")

    # --- internal anchors -------------------------------------------------
    anchors = {_slug(m) for m in re.findall(r"^#{1,6}\s+(.+?)\s*$", text, re.M)}
    anchors |= set(re.findall(r'\bid\s*=\s*"([^"]+)"', text))
    anchors |= set(re.findall(r'\bname\s*=\s*"([^"]+)"', text))
    hrefs = re.findall(r'<a\b[^>]*\bhref\s*=\s*"([^"]*)"', text, re.I)
    hrefs += [href for href in re.findall(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text)]
    for href in hrefs:
        if href.startswith("#"):
            check(href[1:] in anchors, f"README anchor does not resolve: {href}")

    # --- link destinations ------------------------------------------------
    allowed_external = (
        "https://github.com/symbiotex01",
        "https://symbiotex01.github.io/ayushverse/",
        "https://arya-hazel-tau.vercel.app/",
        "mailto:ayushnavale210@gmail.com",
    )
    banned_hosts = (
        "img.shields.io",
        "shields.io",
        "github-readme-stats",
        "streak-stats",
        "github-readme-activity-graph",
        "linkedin.com",
    )
    for href in hrefs:
        if not href:
            continue
        check(not href.startswith("http://"), f"insecure http link in README: {href}")
        if href.startswith("#"):
            continue
        if re.match(r"^(?:https?:)?//|^mailto:", href, re.I):
            check(not any(host in href.lower() for host in banned_hosts),
                  f"banned third-party service in README: {href}")
            check(href.lower().startswith(allowed_external),
                  f"unverified external destination in README: {href}")
            continue
        path = _local_path(href)
        if path:
            check((ROOT / path).exists(), f"README link target does not exist: {href}")

    # --- content rules ----------------------------------------------------
    lowered = text.lower()
    required_text = {
        "MITAOE": "MIT Academy of Engineering, Pune",
        "email": "ayushnavale210@gmail.com",
        "medical": "not a medical device",
        "telemetry": "public GitHub telemetry",
        "evidence": "verified public repository",
        "identity": "Ayush Amol Navale",
    }
    for label, needle in required_text.items():
        check(needle.lower() in lowered, f"README missing required content: {label}")

    banned_terms = (
        "campus club hub",
        "netsage",
        "hypoguard",
        "safebite",
        "followers",
        "img.shields.io",
        "github-readme-stats",
        "streak-stats",
        "github-readme-activity-graph",
        "linkedin.com",
        "profile.config.json",
        "configure.py",
        "data:image",
        "base64,",
    )
    for term in banned_terms:
        check(term.lower() not in lowered, f"README contains banned or stale term: {term}")

    for placeholder in ("PENDING", "NOT CONFIGURED"):
        check(placeholder not in text,
              f"README contains banned or stale term: {placeholder}")

    check("<!--@P" not in text, "README still contains old placeholder markers")
    return referenced


# ---------------------------------------------------------------------------
# SVG validation
# ---------------------------------------------------------------------------

def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def validate_svg(rel: str, strict_title: bool = True) -> None:
    path = ROOT / rel
    check(path.exists(), f"required SVG is missing: {rel}")
    if not path.exists():
        return
    raw = read_text(path)
    check("<script" not in raw.lower(), f"script element in SVG: {rel}")
    check("<foreignobject" not in raw.lower(), f"foreignObject in SVG: {rel}")
    check("<iframe" not in raw.lower(), f"iframe in SVG: {rel}")
    check("@font-face" not in raw.lower() and "@import" not in raw.lower(),
          f"external font/CSS reference in SVG: {rel}")
    check("data:image" not in raw.lower(), f"embedded raster data in SVG: {rel}")

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        check(False, f"invalid XML in {rel}: {exc}")
        return

    check(_local_name(root.tag) == "svg", f"root element is not svg: {rel}")
    viewbox = root.get("viewBox")
    check(bool(viewbox), f"SVG has no viewBox: {rel}")
    if viewbox:
        parts = re.split(r"[\s,]+", viewbox.strip())
        check(len(parts) == 4 and all(re.fullmatch(r"-?\d+(?:\.\d+)?", p) for p in parts),
              f"invalid viewBox in {rel}: {viewbox}")
    children = {_local_name(child.tag) for child in root}
    if strict_title:
        check("title" in children, f"SVG has no <title>: {rel}")
    check("desc" in children, f"SVG has no <desc>: {rel}")

    for element in root.iter():
        name = _local_name(element.tag)
        check(name not in ("script", "foreignobject", "iframe", "image"),
              f"disallowed <{name}> in {rel}")
        for attr, value in element.attrib.items():
            attr_name = _local_name(attr)
            if attr_name.startswith("on"):
                check(False, f"event handler {attr_name}= in {rel}")
            if attr_name == "href":
                check(value.startswith("#"), f"external href in {rel}: {value[:80]}")
            if "url(http" in value.lower() or "url(data:" in value.lower():
                check(False, f"external CSS url() in {rel}")
        if name in ("animate", "animatemotion", "animatetransform", "set"):
            check(bool(element.get("dur") or element.get("begin")),
                  f"SMIL animation without timing in {rel}")
            if name == "animate":
                check(bool(element.get("attributeName")),
                      f"animate element without attributeName in {rel}")

    size = path.stat().st_size
    check(size <= MAX_SVG, f"SVG exceeds {MAX_SVG // 1024} KB: {rel} ({size / 1024:.1f} KB)")


def validate_expected_dimensions() -> None:
    expected = {
        "assets/banner/hero.svg": (1600, 560),
        "assets/logo/symbiotex-sigil.svg": (900, 900),
        "assets/logo/symbiotex-sigil-static.svg": (900, 900),
        "assets/animations/signature.svg": (1600, 420),
        "assets/animations/neural-field.svg": (1600, 380),
        "assets/graphics/divider.svg": (1600, 54),
        "assets/graphics/constellation.svg": (1400, 820),
        "assets/projects/ayushverse.svg": (1600, 232),
        "assets/projects/netpulse.svg": (1600, 232),
        "assets/projects/glucoguard.svg": (1600, 232),
        "assets/graphics/telemetry.svg": (1600, 660),
        "assets/motion/banner-organic.svg": (1600, 560),
        "assets/motion/banner-organic-still.svg": (1600, 560),
        "assets/motion/tendril-growth.svg": (1000, 600),
        "assets/motion/tendril-growth-still.svg": (1000, 600),
        "assets/motion/neural-network.svg": (1200, 620),
        "assets/motion/neural-network-still.svg": (1200, 620),
        "assets/logo/symbiotex-sigil-still.svg": (900, 900),
    }
    for rel, (want_w, want_h) in expected.items():
        path = ROOT / rel
        if not path.exists():
            continue
        match = re.search(r'viewBox="([^"]+)"', read_text(path))
        if not match:
            continue
        parts = re.split(r"[\s,]+", match.group(1).strip())
        if len(parts) != 4:
            continue
        got = (float(parts[2]), float(parts[3]))
        check(got == (want_w, want_h),
              f"unexpected dimensions for {rel}: {got[0]:g}x{got[1]:g}, expected {want_w}x{want_h}")


# ---------------------------------------------------------------------------
# Motion validation
# ---------------------------------------------------------------------------

MOTION_SCENES = {
    "banner-organic": {
        "width": 1600, "height": 560, "duration": 6.4, "fps": 12.5,
        "frame_count": 80, "frame_duration_ms": 80,
        "gif_width": 800, "gif_height": 280, "freeze_phase": 0.5,
        "seed": "SX-ORGANIC-BANNER-V1",
        "title": "SYMBIOTEX organic motion banner",
    },
    "tendril-growth": {
        "width": 1000, "height": 600, "duration": 7.2, "fps": 12.5,
        "frame_count": 90, "frame_duration_ms": 80,
        "gif_width": 800, "gif_height": 480, "freeze_phase": 0.5,
        "seed": "SX-TENDRIL-GROWTH-V1",
        "title": "SYMBIOTEX tendril growth study",
    },
    "neural-network": {
        "width": 1200, "height": 620, "duration": 7.2, "fps": 12.5,
        "frame_count": 90, "frame_duration_ms": 80,
        "gif_width": 800, "gif_height": 413, "freeze_phase": 0.5,
        "seed": "SX-NEURAL-FIELD-V1",
        "title": "SYMBIOTEX neural field",
    },
}


def _smil_count(root: ET.Element) -> int:
    return sum(1 for element in root.iter()
               if _local_name(element.tag)
               in ("animate", "animatetransform", "animatemotion", "set"))


def validate_motion() -> None:
    doc_path = ROOT / "docs" / "MOTION.md"
    check(doc_path.exists(), "docs/MOTION.md is missing")
    if doc_path.exists():
        body = read_text(doc_path)
        for needle in ("Fixed-topology morphing", "build.py --check",
                       "prefers-reduced-motion", "Phase 1 compatibility",
                       "Limitations", "disposal=1", "validate_assets.py"):
            check(needle.lower() in body.lower(),
                  f"docs/MOTION.md is missing: {needle}")

    text = read_text(README) if README.exists() else ""
    check("<picture>" in text, "README has no reduced-motion <picture>")
    check('media="(prefers-reduced-motion: reduce)"' in text,
          "README picture has no reduced-motion media query")
    check('srcset="assets/hero/hero-still.webp"' in text,
          "README picture has no static hero source")
    check('src="assets/hero/hero-beyond-the-wall.webp"' in text,
          "README does not embed the flagship Night's Watch hero")
    check("docs/asset-attribution.md" in text,
          "README does not link docs/asset-attribution.md")
    for scene in ("tendril-growth", "neural-network"):
        check(f'<img src="assets/motion/{scene}.svg"' not in text,
              f"README embeds non-flagship scene: {scene}")

    manifest_path = ROOT / "assets" / "motion" / "manifest.json"
    check(manifest_path.exists(), "assets/motion/manifest.json is missing")
    if not manifest_path.exists():
        return
    try:
        manifest = json.loads(read_text(manifest_path))
    except json.JSONDecodeError as exc:
        check(False, f"motion manifest JSON is invalid: {exc}")
        return
    check(manifest.get("schema") == 1, "motion manifest schema mismatch")
    check(manifest.get("engine") == "SYMBIOTEX organic motion engine",
          "motion manifest engine label mismatch")
    check(manifest.get("generated_by") == "scripts/animation/build.py",
          "motion manifest generator mismatch")

    scenes = manifest.get("scenes") or {}
    check(set(scenes) == set(MOTION_SCENES),
          "motion manifest scenes do not match the expected registry")
    total_svg = 0
    for key, expected in MOTION_SCENES.items():
        entry = scenes.get(key) or {}
        for field, value in expected.items():
            check(entry.get(field) == value,
                  f"motion manifest {field} mismatch for {key}")
        files = entry.get("files") or {}
        for variant, name, animated in (
            ("animated", f"{key}.svg", True),
            ("still", f"{key}-still.svg", False),
        ):
            record = files.get(variant) or {}
            rel = f"assets/motion/{name}"
            path = ROOT / rel
            check(record.get("path") == rel,
                  f"motion manifest path mismatch for {key} {variant}")
            check(path.exists(), f"motion SVG is missing: {rel}")
            if not path.exists():
                continue
            data = path.read_bytes()
            total_svg += len(data)
            check(record.get("bytes") == len(data),
                  f"motion manifest byte count mismatch for {key} {variant}")
            check(record.get("sha256") == _sha256(data),
                  f"motion manifest hash mismatch for {key} {variant}")
            try:
                root = ET.fromstring(data.decode("utf-8"))
            except ET.ParseError as exc:
                check(False, f"invalid motion SVG {rel}: {exc}")
                continue
            smil = _smil_count(root)
            if animated:
                check(smil > 0, f"animated motion SVG has no SMIL: {rel}")
            else:
                check(smil == 0, f"motion still contains {smil} SMIL element(s): {rel}")
            check(root.get("width") == str(expected["width"]) and
                  root.get("height") == str(expected["height"]),
                  f"motion SVG dimensions mismatch: {rel}")
            check(root.get("viewBox") ==
                  f"0 0 {expected['width']} {expected['height']}",
                  f"motion SVG viewBox mismatch: {rel}")

        gif_record = files.get("gif") or {}
        gif_rel = f"assets/motion/{key}.gif"
        gif_path = ROOT / gif_rel
        check(gif_record.get("path") == gif_rel,
              f"motion manifest GIF path mismatch for {key}")
        check(gif_path.exists(), f"motion GIF is missing: {gif_rel}")
        if gif_path.exists():
            data = gif_path.read_bytes()
            check(0 < len(data) <= MAX_GIF,
                  f"motion GIF exceeds {MAX_GIF // 1024 // 1024} MB: {gif_rel}")
            check(gif_record.get("bytes") == len(data),
                  f"motion manifest GIF size mismatch for {key}")
            check(gif_record.get("sha256") == _sha256(data),
                  f"motion manifest GIF hash mismatch for {key}")
            info = _gif_metadata(gif_path)
            check(info is not None, f"invalid GIF structure: {gif_rel}")
            if info:
                check((info["width"], info["height"]) ==
                      (expected["gif_width"], expected["gif_height"]),
                      f"motion GIF dimensions mismatch: {gif_rel}")
                check(info["frames"] == expected["frame_count"],
                      f"motion GIF frame count mismatch: {gif_rel}")
                check(info["loop"] == 0, f"motion GIF does not loop forever: {gif_rel}")
                check(info["global_table"] and info["local_tables"] == 0,
                      f"motion GIF does not use one global colour table: {gif_rel}")
                check(len(info["delays"]) == info["frames"] and
                      set(info["delays"]) == {expected["frame_duration_ms"] // 10},
                      f"motion GIF frame delays are wrong: {gif_rel}")
                check(gif_record.get("frames") == info["frames"],
                      f"motion manifest GIF frames mismatch for {key}")
                check(gif_record.get("duration_ms") == expected["frame_duration_ms"],
                      f"motion manifest GIF duration mismatch for {key}")
                check(gif_record.get("loop") == 0,
                      f"motion manifest GIF loop mismatch for {key}")
                check(gif_record.get("width") == info["width"] and
                      gif_record.get("height") == info["height"],
                      f"motion manifest GIF dimensions mismatch for {key}")

    check(total_svg <= MAX_MOTION_SVG_TOTAL,
          f"motion SVG total is {total_svg / 1024:.0f} KB, "
          f"over {MAX_MOTION_SVG_TOTAL // 1024} KB")

    sigil = manifest.get("sigil") or {}
    sigil_rel = "assets/logo/symbiotex-sigil-still.svg"
    sigil_path = ROOT / sigil_rel
    check(sigil.get("path") == sigil_rel, "motion manifest sigil path mismatch")
    check(sigil_path.exists(), f"static sigil is missing: {sigil_rel}")
    if sigil_path.exists():
        data = sigil_path.read_bytes()
        check(sigil.get("bytes") == len(data), "motion manifest sigil size mismatch")
        check(sigil.get("sha256") == _sha256(data), "motion manifest sigil hash mismatch")
        check(sigil.get("smil") == 0, "motion manifest sigil is not static")
        try:
            root = ET.fromstring(data.decode("utf-8"))
        except ET.ParseError as exc:
            check(False, f"invalid static sigil XML: {exc}")
        else:
            check(_smil_count(root) == 0, "static sigil contains SMIL")
            check(root.get("width") == "900" and root.get("height") == "900",
                  "static sigil dimensions are not 900x900")
        phase1 = ROOT / "assets" / "logo" / "symbiotex-sigil-static.svg"
        check(phase1.exists(), "Phase 1 sigil is missing")
        if phase1.exists():
            check(phase1.read_bytes() != data,
                  "new static sigil overwrote the Phase 1 sigil")


# ---------------------------------------------------------------------------
# Telemetry validation
# ---------------------------------------------------------------------------

def validate_telemetry() -> None:
    path = ROOT / "data" / "telemetry.json"
    check(path.exists(), "data/telemetry.json is missing")
    if not path.exists():
        return
    try:
        snap = json.loads(read_text(path))
    except json.JSONDecodeError as exc:
        check(False, f"telemetry JSON is invalid: {exc}")
        return

    for key in ("user", "public_repos", "repos", "languages", "calendar", "contributions",
                "active_days", "tracked_days", "levels", "window", "generated_at", "scope"):
        check(key in snap, f"telemetry snapshot missing key: {key}")

    calendar = snap.get("calendar") or []
    check(len(calendar) >= 300, "telemetry calendar is too short")
    dates = []
    counts = []
    for day in calendar:
        try:
            dates.append(dt.date.fromisoformat(day["date"]))
            counts.append(int(day["count"]))
            check(0 <= int(day["level"]) <= 4, f"invalid contribution level on {day.get('date')}")
        except (KeyError, ValueError, TypeError) as exc:
            check(False, f"invalid calendar cell: {day!r} ({exc})")
    check(dates == sorted(dates), "telemetry calendar is not sorted")
    check(all((b - a).days == 1 for a, b in zip(dates, dates[1:])),
          "telemetry calendar has gaps")
    check(sum(counts) == snap.get("contributions"),
          "telemetry contribution total does not match the calendar")
    check(sum(1 for c in counts if c > 0) == snap.get("active_days"),
          "telemetry active-day count does not match the calendar")
    check(len(calendar) == snap.get("tracked_days"),
          "telemetry tracked-day count does not match the calendar")
    levels = snap.get("levels") or {}
    check(sum(int(v) for v in levels.values()) == len(calendar),
          "telemetry level totals do not cover the calendar")
    window = snap.get("window") or {}
    if dates:
        check(window.get("since") == dates[0].isoformat(),
              "telemetry window start does not match the calendar")
        check(window.get("until") == dates[-1].isoformat(),
              "telemetry window end does not match the calendar")
    check(snap.get("scope") == "public contributions only",
          "telemetry scope must remain public-only")

    languages = snap.get("languages") or {}
    check(bool(languages), "telemetry languages are empty")
    check(sum(int(v) for v in languages.values()) > 1_000_000,
          "telemetry language byte total looks incomplete")
    for name in ("HTML", "CSS", "JavaScript", "Python"):
        check(name in languages, f"telemetry languages missing verified family: {name}")

    repos = snap.get("repos") or []
    names = {repo.get("name") for repo in repos}
    for name in ("ayushverse", "netpulse", "GlucoGuard-T1D"):
        check(name in names, f"telemetry snapshot missing verified project: {name}")
    check(len(repos) == snap.get("public_repos"),
          "telemetry public repository count does not match the repository list")

    try:
        generated = dt.datetime.fromisoformat(str(snap.get("generated_at")).replace("Z", "+00:00"))
        check(generated.tzinfo is not None, "telemetry generated_at has no timezone")
    except ValueError:
        check(False, "telemetry generated_at is not a valid ISO timestamp")


# ---------------------------------------------------------------------------
# Workflow validation
# ---------------------------------------------------------------------------

def _workflow(name: str) -> dict:
    path = ROOT / ".github" / "workflows" / name
    check(path.exists(), f"workflow is missing: {name}")
    if not path.exists():
        return {}
    if yaml is None:
        check(False, "PyYAML is required to validate workflows")
        return {}
    try:
        data = yaml.safe_load(read_text(path))
    except yaml.YAMLError as exc:
        check(False, f"invalid YAML in {name}: {exc}")
        return {}
    check(isinstance(data, dict), f"workflow {name} did not parse to a mapping")
    if not isinstance(data, dict):
        return {}
    triggers = data.get("on", data.get(True))
    check(isinstance(triggers, dict), f"workflow {name} has no trigger mapping")
    if isinstance(triggers, dict):
        check("schedule" in triggers or name in ("validate.yml", "motion.yml"),
              f"workflow {name} has no schedule trigger")
        check("workflow_dispatch" in triggers, f"workflow {name} has no manual trigger")
        check("pull_request_target" not in triggers, f"unsafe pull_request_target in {name}")
        schedule = triggers.get("schedule") or []
        if schedule:
            check(isinstance(schedule, list), f"workflow {name} schedule is malformed")
            for entry in schedule:
                cron = str((entry or {}).get("cron", ""))
                check(len(cron.split()) == 5, f"workflow {name} has an invalid cron: {cron}")
        if name == "validate.yml":
            check("push" in triggers and "pull_request" in triggers,
                  "validate.yml should run on push and pull_request")
        if name == "motion.yml":
            check("push" in triggers and "pull_request" in triggers and
                  "workflow_dispatch" in triggers,
                  "motion.yml should run on push, pull_request and dispatch")
            paths = (triggers.get("push") or {}).get("paths") or []
            for expected_path in ("assets/motion/**", "docs/MOTION.md",
                                  "scripts/animation/**"):
                check(expected_path in paths,
                      f"motion.yml push paths do not cover {expected_path}")
    permissions = data.get("permissions") or {}
    if name in ("snake.yml", "telemetry.yml"):
        check(permissions.get("contents") == "write",
              f"{name} needs contents: write to commit its output")
    else:
        check(permissions.get("contents") == "read",
              f"{name} must keep contents: read")

    jobs = data.get("jobs") or {}
    check(bool(jobs), f"workflow {name} has no jobs")
    uses = []
    runs = []
    for job in (jobs.values() if isinstance(jobs, dict) else []):
        for step in (job or {}).get("steps", []) or []:
            if "uses" in step:
                uses.append(str(step["uses"]))
            if "run" in step:
                runs.append(str(step["run"]))
    for action in uses:
        check("@" in action, f"unversioned action in {name}: {action}")
        check(not action.endswith(("@main", "@master")),
              f"unpinned branch action in {name}: {action}")
    joined = "\n".join(runs)
    if name == "snake.yml":
        check(any(a.startswith("Platane/snk/svg-only@v3") for a in uses),
              "snake.yml must use Platane/snk/svg-only@v3")
        check("assets/animations/snake-dark.svg" in joined or
              "assets/animations/snake-dark.svg" in read_text(path),
              "snake.yml does not target snake-dark.svg")
        check("assets/animations/snake-light.svg" in read_text(path),
              "snake.yml does not target snake-light.svg")
    if name == "telemetry.yml":
        check("scripts/telemetry.py" in joined, "telemetry.yml does not run telemetry.py")
        check("data/telemetry.json" in joined, "telemetry.yml does not commit the snapshot")
        check("assets/graphics/telemetry.svg" in joined, "telemetry.yml does not commit the card")
    if name == "validate.yml":
        check("scripts/nights_watch/validate_nw.py" in joined,
              "validate.yml does not run validate_nw.py")
        check("scripts/requirements.txt" in joined,
              "validate.yml does not install requirements")
    if name == "motion.yml":
        check("scripts/requirements-motion.txt" in joined,
              "motion.yml does not install the motion requirements")
        check("scripts/animation/build.py --check" in joined,
              "motion.yml does not run the deterministic build check")
        check("scripts/animation/validate_assets.py" in joined,
              "motion.yml does not validate the rendered assets")
        check("scripts/validate_profile.py" in joined,
              "motion.yml does not validate the profile")
        check("unittest discover -s tests" in joined,
              "motion.yml does not run the unit suite")
        check("tests.animation.test_visual" in joined,
              "motion.yml does not run the visual regression test")
        jobs_data = data.get("jobs") or {}
        containers = [str((job or {}).get("container", ""))
                      for job in jobs_data.values()]
        check(any(value.startswith("mcr.microsoft.com/playwright/python")
                  for value in containers),
              "motion.yml does not use the Playwright Python image")
        check(any(action.startswith("actions/upload-artifact@") for action in uses),
              "motion.yml does not upload visual diffs")
        check("tests/animation/baselines/diffs/" in read_text(path),
              "motion.yml does not collect the visual diff directory")
    check(not re.search(r"secrets\.(?!GITHUB_TOKEN)", read_text(path)),
          f"workflow {name} references an unexpected secret")
    return data


# ---------------------------------------------------------------------------
# Repository hygiene and docs
# ---------------------------------------------------------------------------

def validate_files() -> None:
    required = (
        "assets/banner/hero.svg",
        "assets/banner/hero.gif",
        "assets/logo/symbiotex-sigil.svg",
        "assets/logo/symbiotex-sigil-static.svg",
        "assets/animations/signature.svg",
        "assets/animations/neural-field.svg",
        "assets/graphics/divider.svg",
        "assets/graphics/constellation.svg",
        "assets/projects/ayushverse.svg",
        "assets/projects/netpulse.svg",
        "assets/projects/glucoguard.svg",
        "assets/graphics/telemetry.svg",
        "assets/animations/snake-dark.svg",
        "assets/animations/snake-light.svg",
        "assets/social/preview.png",
        "assets/motion/banner-organic.svg",
        "assets/motion/banner-organic-still.svg",
        "assets/motion/banner-organic.gif",
        "assets/motion/tendril-growth.svg",
        "assets/motion/tendril-growth-still.svg",
        "assets/motion/tendril-growth.gif",
        "assets/motion/neural-network.svg",
        "assets/motion/neural-network-still.svg",
        "assets/motion/neural-network.gif",
        "assets/motion/manifest.json",
        "assets/logo/symbiotex-sigil-still.svg",
        "data/telemetry.json",
        "scripts/telemetry.py",
        "scripts/render_media.py",
        "scripts/preview_assets.py",
        "scripts/validate_profile.py",
        "scripts/requirements.txt",
        "scripts/requirements-motion.txt",
        "scripts/animation/build.py",
        "scripts/animation/export.py",
        "scripts/animation/validate_assets.py",
        "scripts/animation/perf.py",
        "tests/animation/baselines/manifest.json",
        "docs/DESIGN.md",
        "docs/DEPLOYMENT.md",
        "docs/CUSTOMIZATION.md",
        "docs/ASSET-CREDITS.md",
        "docs/MOTION.md",
        ".github/workflows/snake.yml",
        ".github/workflows/telemetry.yml",
        ".github/workflows/validate.yml",
        ".github/workflows/motion.yml",
    )
    for rel in required:
        check((ROOT / rel).exists(), f"required file is missing: {rel}")

    baselines = sorted((ROOT / "tests" / "animation" / "baselines").glob("*.png"))
    check(len(baselines) == 9,
          f"expected 9 visual baselines, found {len(baselines)}")

    for font in ("Archivo-variable.ttf", "InstrumentSerif-Italic.ttf",
                 "MrsSaintDelafield-Regular.ttf"):
        check((ROOT / "scripts" / "fonts" / font).exists(), f"bundled font missing: {font}")
    for licence in ("OFL-Archivo.txt", "OFL-InstrumentSerif.txt",
                    "OFL-MrsSaintDelafield.txt"):
        check((ROOT / "scripts" / "fonts" / licence).exists(), f"font licence missing: {licence}")

    obsolete = (
        "assets/banner.svg",
        "assets/banner.gif",
        "assets/terminal.svg",
        "assets/identity-card.svg",
        "assets/section-divider.svg",
        "assets/venom-eyes.svg",
        "assets/animations/contribution-snake.svg",
        "assets/animations/symbiote-animation.svg",
        "assets/projects/file-01.svg",
        "assets/projects/file-02.svg",
        "assets/projects/file-03.svg",
        "assets/projects/file-04.svg",
        "assets/projects/file-05.svg",
        "scripts/configure.py",
        "scripts/audit_github.py",
        "scripts/audit_repos.py",
        "scripts/build/build_gif.py",
        "scripts/build/build_readme.py",
        "scripts/build/build_svgs.py",
        "profile.config.json",
    )
    for rel in obsolete:
        check(not (ROOT / rel).exists(), f"obsolete file still present: {rel}")

    for rel, size, limit in (
        ("assets/banner/hero.gif", 0, MAX_GIF),
        ("assets/social/preview.png", 0, 1024 * 1024),
    ):
        path = ROOT / rel
        if path.exists():
            check(path.stat().st_size > 0 and path.stat().st_size < limit,
                  f"asset size out of budget: {rel}")

    hero_gif = _image_size(ROOT / "assets" / "banner" / "hero.gif")
    check(hero_gif == (640, 224), f"hero.gif has unexpected dimensions: {hero_gif}")
    preview = _image_size(ROOT / "assets" / "social" / "preview.png")
    check(preview == (1280, 640), f"social preview has unexpected dimensions: {preview}")

    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8") if (ROOT / ".gitignore").exists() else ""
    check("tmp/" in ignore, ".gitignore does not exclude tmp/")
    check("__pycache__/" in ignore, ".gitignore does not exclude __pycache__/")

    stale = (
        "profile.config.json",
        "scripts/configure.py",
        "scripts/build/build_svgs.py",
        "scripts/build/build_gif.py",
        "scripts/build/build_readme.py",
        "assets/banner.svg",
        "assets/banner.gif",
        "assets/terminal.svg",
        "assets/identity-card.svg",
        "assets/section-divider.svg",
        "assets/venom-eyes.svg",
        "assets/animations/contribution-snake.svg",
        "assets/animations/symbiote-animation.svg",
        "github-readme-stats",
        "streak-stats",
        "github-readme-activity-graph",
        "img.shields.io",
    )
    for doc in (ROOT / "docs").glob("*.md"):
        body = read_text(doc)
        for token in stale:
            check(token not in body, f"stale reference in {doc.name}: {token}")

    markdown_files = list(ROOT.glob("*.md")) + sorted((ROOT / "docs").glob("*.md"))
    for md in markdown_files:
        body = read_text(md)
        for target in re.findall(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)", body):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path = _local_path(target)
            if path:
                check((ROOT / path).exists(), f"broken local link in {md.name}: {target}")


def validate_asset_budget(referenced: set[str]) -> None:
    total = 0
    for rel in sorted(referenced):
        path = ROOT / rel
        if path.exists():
            total += path.stat().st_size
    check(total <= MAX_REFERENCED_TOTAL,
          f"README asset payload is {total / 1024:.0f} KB, over {MAX_REFERENCED_TOTAL // 1024} KB")
    print(f"  referenced asset payload: {total / 1024:.0f} KB")


def main() -> int:
    print("SYMBIOTEX profile validation")
    print("-" * 48)

    referenced = validate_readme()
    validate_asset_budget(referenced)

    print("  checking SVG safety and dimensions")
    strict = (
        "assets/banner/hero.svg",
        "assets/logo/symbiotex-sigil.svg",
        "assets/logo/symbiotex-sigil-static.svg",
        "assets/animations/signature.svg",
        "assets/animations/neural-field.svg",
        "assets/graphics/divider.svg",
        "assets/graphics/constellation.svg",
        "assets/projects/ayushverse.svg",
        "assets/projects/netpulse.svg",
        "assets/projects/glucoguard.svg",
        "assets/graphics/telemetry.svg",
        "assets/motion/banner-organic.svg",
        "assets/motion/banner-organic-still.svg",
        "assets/motion/tendril-growth.svg",
        "assets/motion/tendril-growth-still.svg",
        "assets/motion/neural-network.svg",
        "assets/motion/neural-network-still.svg",
        "assets/logo/symbiotex-sigil-still.svg",
    )
    for rel in strict:
        validate_svg(rel, strict_title=True)
    for rel in ("assets/animations/snake-dark.svg", "assets/animations/snake-light.svg"):
        # The Platane action replaces these with a valid SVG that has a <desc>
        # but no <title>, so title checking is intentionally relaxed.
        validate_svg(rel, strict_title=False)
    validate_expected_dimensions()

    print("  checking organic motion assets")
    validate_motion()

    print("  checking public telemetry")
    validate_telemetry()

    print("  checking workflows")
    for name in ("snake.yml", "telemetry.yml", "validate.yml", "motion.yml"):
        _workflow(name)

    print("  checking repository hygiene and docs")
    validate_files()

    print("-" * 48)
    for message in WARNINGS:
        print(f"  warn  {message}")
    if FAILURES:
        print(f"FAILED: {len(FAILURES)} issue(s)")
        for message in FAILURES:
            print(f"  - {message}")
        return 1
    print(f"PASS: {PASSES} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
