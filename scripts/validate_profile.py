#!/usr/bin/env python3
"""Validate the SYMBIOTEX profile before publishing.

Checks the README, local assets, SVG safety, telemetry arithmetic, workflows,
docs and file budgets. No network access is required.

Usage:
    python scripts/validate_profile.py
"""
from __future__ import annotations

import datetime as dt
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
MAX_REFERENCED_TOTAL = 700 * 1024
MAX_GIF = 2 * 1024 * 1024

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
    return value.lstrip("./")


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
        "telemetry": "Public telemetry",
        "evidence": "Evidence log",
        "identity": "Ayush Amol Navale",
    }
    for label, needle in required_text.items():
        check(needle.lower() in lowered, f"README missing required content: {label}")

    banned_terms = (
        "campus club hub",
        "netsage",
        "hypoguard",
        "safebite",
        "sih_research_material",
        "followers",
        "img.shields.io",
        "github-readme-stats",
        "streak-stats",
        "github-readme-activity-graph",
        "linkedin.com",
        "profile.config.json",
        "configure.py",
        "PENDING",
        "NOT CONFIGURED",
        "data:image",
        "base64,",
    )
    for term in banned_terms:
        check(term.lower() not in lowered, f"README contains banned or stale term: {term}")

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
        check("schedule" in triggers or name == "validate.yml",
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
        check("scripts/validate_profile.py" in joined,
              "validate.yml does not run validate_profile.py")
        check("scripts/requirements.txt" in joined,
              "validate.yml does not install requirements")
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
        "data/telemetry.json",
        "scripts/telemetry.py",
        "scripts/render_media.py",
        "scripts/preview_assets.py",
        "scripts/validate_profile.py",
        "scripts/requirements.txt",
        "docs/DESIGN.md",
        "docs/DEPLOYMENT.md",
        "docs/CUSTOMIZATION.md",
        "docs/ASSET-CREDITS.md",
        ".github/workflows/snake.yml",
        ".github/workflows/telemetry.yml",
        ".github/workflows/validate.yml",
    )
    for rel in required:
        check((ROOT / rel).exists(), f"required file is missing: {rel}")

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
    )
    for rel in strict:
        validate_svg(rel, strict_title=True)
    for rel in ("assets/animations/snake-dark.svg", "assets/animations/snake-light.svg"):
        # The Platane action replaces these with a valid SVG that has a <desc>
        # but no <title>, so title checking is intentionally relaxed.
        validate_svg(rel, strict_title=False)
    validate_expected_dimensions()

    print("  checking public telemetry")
    validate_telemetry()

    print("  checking workflows")
    for name in ("snake.yml", "telemetry.yml", "validate.yml"):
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
