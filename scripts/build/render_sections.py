#!/usr/bin/env python3
"""Render the editorial sections that sit between the hero and the signature.

Everything here is deterministic vector art: a neural field, a technical
constellation, project specimen plates, a public-data telemetry panel and a
local contribution-crawler fallback. No external images, fonts or scripts are
required at runtime.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import random
from pathlib import Path

from .palette import (BLACK, BLOOD, DEEP, DIM, HOT, INK, LINE, MONO, PANEL,
                      PANEL_2, RED, SILVER, SILVER_BRIGHT, SILVER_DIM, VOID,
                      WHITE)
from .svgkit import (blur_filter, brackets, chrome_gradient, circle, doc, esc,
                     glow_filter, grain_filter, label, line, linear_gradient,
                     n, path, radial_gradient, rect)
from .typography import ARCHIVO, SERIF
from .util import write

ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _star_field(rng: random.Random, w: int, h: int, count: int,
                inset: int = 20, max_r: float = 1.15) -> str:
    out = []
    for _ in range(count):
        x, y = rng.uniform(inset, w - inset), rng.uniform(inset, h - inset)
        r = rng.choice((.35, .45, .55, .7, .9, 1.2))
        r = min(r, max_r)
        out.append(circle(x, y, r, fill=SILVER if rng.random() > .78 else SILVER_DIM,
                          opacity=n(rng.uniform(.16, .58), 2)))
    return "".join(out)


def _grid(w: int, h: int, step_x: int, step_y: int) -> str:
    parts = [f"M{x} 0V{h}" for x in range(0, w + 1, step_x)]
    parts += [f"M0 {y}H{w}" for y in range(0, h + 1, step_y)]
    return path("".join(parts))


def _display(text: str, size: float, x: float, y: float, fill=SILVER,
             tracking: float = 0.0, anchor: str = "start",
             font=ARCHIVO, opacity: float = 1.0) -> tuple[str, float]:
    d, width = font.path(text, size, x, y, tracking=tracking, anchor=anchor)
    return path(d, fill=fill, opacity=opacity), width


def _block_label(x: float, y: float, index: str, text: str, color=DIM) -> str:
    return (
        line(x, y - 4, x + 34, y - 4, RED, 1.2, .85)
        + label(x + 46, y, f"{index} / {text}", 9.5, color, tracking=2.6, opacity=.8)
    )


def _micro_footer(w: int, h: int, left: str, right: str) -> str:
    return (
        line(52, h - 41, w - 52, h - 41, LINE, .7, .7)
        + label(52, h - 20, left, 9, DIM, tracking=2.2, opacity=.7)
        + label(w - 52, h - 20, right, 9, DIM, "end", 2.2, .7)
        + brackets(w, h, 22, 34, SILVER, .17, .7)
    )


def _box_glow(prefix: str, w: int, h: int, cx: float, cy: float,
              color: str = RED, opacity: float = .5) -> tuple[str, str]:
    defs = radial_gradient(
        f"{prefix}-bloom",
        [(0, color, opacity), (.26, DEEP, opacity * .35),
         (.62, "#160003", opacity * .12), (1, BLACK, 0)],
        cx=.5, cy=.5, r=.5,
    )
    body = circle(cx, cy, max(w, h) * .62, fill=f"url(#{prefix}-bloom)")
    return defs, body


# ---------------------------------------------------------------------------
# Interlude: the signal field
# ---------------------------------------------------------------------------

def build_neural_field() -> str:
    w, h = 1600, 380
    prefix = "nf"
    rng = random.Random(90210)
    defs, bloom = _box_glow(prefix, w, h, 1190, 190, RED, .52)
    defs += (
        linear_gradient(f"{prefix}-type",
                        [(0, WHITE, None), (.52, "#DDE2E8", None), (1, "#8B9199", None)],
                        x1=0, y1=0, x2=0, y2=1)
        + linear_gradient(f"{prefix}-rule", [(0, RED, 0), (.35, RED, .85), (1, RED, 0)],
                          x1=0, y1=0, x2=1, y2=0)
        + glow_filter(f"{prefix}-glow", 6, RED, .75)
        + grain_filter(f"{prefix}-grain", .86, 2, .055)
    )
    body = [rect(0, 0, w, h, fill=BLACK), bloom]
    body.append(f'<g opacity=".55">{_star_field(rng, w, h, 120, 24, .9)}</g>')
    body.append(f'<g fill="none" stroke="{SILVER}" stroke-width=".5" opacity=".026">'
                f'{_grid(w, h, 80, 38)}</g>')
    body.append(circle(1080, 190, 250, fill="none", stroke=LINE, sw=.7, opacity=.32))
    body.append(circle(1080, 190, 306, fill="none", stroke=LINE, sw=.5, opacity=.18,
                       extra="stroke-dasharray='2 18'"))

    # Left: a field note rather than a statistic.
    body.append(_block_label(70, 74, "02", "FIELD NOTE"))
    phrase1, _ = _display("Curiosity is", 50, 70, 176, f"url(#{prefix}-type)", 0.2, font=SERIF)
    phrase2, _ = _display("the interface.", 50, 70, 229, f"url(#{prefix}-type)", 0.2, font=SERIF)
    body += [phrase1, phrase2]
    body.append(label(72, 276, "AI  ×  SOFTWARE  ×  NETWORKS  ×  DATA  ×  HEALTH",
                      10, SILVER, tracking=2.15, opacity=.82))
    body.append(label(72, 299, "THE PRACTICE / EXPLORE. EXPERIMENT. BUILD. EVOLVE.",
                      9, DIM, tracking=1.85, opacity=.8))
    body.append(line(72, 325, 433, 325, f"url(#{prefix}-rule)", 1, .7))

    # Right: a living network. Nodes are laid out with a minimum separation so
    # the mesh stays legible at README scale.
    nodes: list[tuple[float, float]] = []
    clusters = [(650, 120), (780, 260), (960, 120), (1090, 255), (1260, 120),
                (1385, 245), (1465, 100), (900, 320)]
    while len(nodes) < 54:
        if rng.random() < .58:
            cx, cy = rng.choice(clusters)
            x = rng.gauss(cx, 58)
            y = rng.gauss(cy, 35)
        else:
            x = rng.uniform(540, 1545)
            y = rng.uniform(58, 325)
        x = min(1542, max(538, x))
        y = min(326, max(54, y))
        if all((x - nx) ** 2 + (y - ny) ** 2 >= 42 ** 2 for nx, ny in nodes):
            nodes.append((x, y))

    # Greedy nearest-neighbour mesh, capped so it reads as a constellation
    # rather than a cat's cradle.
    degrees = [0] * len(nodes)
    edges: list[tuple[int, int]] = []
    for i, a in enumerate(nodes):
        candidates = sorted(
            ((math.dist(a, b), j) for j, b in enumerate(nodes) if j != i),
            key=lambda t: t[0],
        )
        for d, j in candidates[:5]:
            if d > 172 or degrees[i] >= 3 or degrees[j] >= 3:
                continue
            if (j, i) in edges or (i, j) in edges:
                continue
            edges.append((i, j))
            degrees[i] += 1
            degrees[j] += 1
            if degrees[i] >= 3:
                break
    for _ in range(12):
        i, j = sorted(rng.sample(range(len(nodes)), 2))
        if math.dist(nodes[i], nodes[j]) < 300 and (i, j) not in edges:
            edges.append((i, j))

    edge_paths = []
    for i, j in edges:
        a, b = nodes[i], nodes[j]
        bend = rng.uniform(-.16, .16)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = (f"M{n(a[0])} {n(a[1])}Q{n(mx - dy * bend)} {n(my + dx * bend)} "
             f"{n(b[0])} {n(b[1])}")
        edge_paths.append(d)
        body.append(path(d, stroke=SILVER_DIM, sw=.65, opacity=n(rng.uniform(.1, .24), 2)))
    body.append(f'<g fill="none" stroke="{SILVER}" stroke-width=".55" opacity=".025">'
                f'{_grid(w, h, 80, 38)}</g>')

    # A few travelling signals make the field feel alive without turning the
    # whole fragment into an animation of hundreds of elements.
    for k, d in enumerate(rng.sample(edge_paths, min(9, len(edge_paths)))):
        dur = rng.uniform(3.8, 7.4)
        body.append(
            f'<path d="{d}" fill="none" stroke="{RED if k % 3 else HOT}" '
            f'stroke-width="{1.1 if k % 2 else 1.5}" stroke-linecap="round" '
            f'stroke-dasharray="14 270" opacity=".72">'
            f'<animate attributeName="stroke-dashoffset" values="284;0" dur="{n(dur)}s" '
            f'begin="{n(-rng.uniform(0, dur))}s" repeatCount="indefinite"/></path>'
        )

    bright = sorted(range(len(nodes)), key=lambda i: degrees[i], reverse=True)[:4]
    for i in bright:
        x, y = nodes[i]
        red = i == bright[0]
        body.append(circle(x, y, 4.2 if red else 2.9,
                           fill=RED if red else SILVER_BRIGHT,
                           opacity=.95 if red else .62,
                           extra=f'filter="url(#{prefix}-glow)"' if red else ""))
        if red:
            for k in range(2):
                body.append(
                    f'<circle cx="{n(x)}" cy="{n(y)}" r="8" fill="none" stroke="{RED}" '
                    f'stroke-width=".8" opacity="0">'
                    f'<animate attributeName="r" values="5;31" dur="5.5s" begin="{n(-k * 2.7)}s" '
                    f'repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values=".55;0" dur="5.5s" '
                    f'begin="{n(-k * 2.7)}s" repeatCount="indefinite"/>'
                    '</circle>'
                )
    for i, (x, y) in enumerate(nodes):
        if i in bright:
            continue
        body.append(circle(x, y, rng.choice((1.0, 1.3, 1.7, 2.2)),
                           fill=SILVER if i % 7 == 0 else SILVER_DIM,
                           opacity=n(rng.uniform(.35, .8), 2)))

    body.append(label(1462, 66, "FIELD COHERENCE / 0.87", 8.2, DIM, "end", 1.8, .5))
    body.append(label(1462, 82, "LIVE MESH / 54 NODES", 8.2, DIM, "end", 1.8, .5))
    body.append(label(70, h - 22, "INTERLUDE / SIGNAL FIELD  —  NOISE IS DATA. CONTEXT IS THE WORK.",
                      8.5, DIM, tracking=2.2, opacity=.6))
    body.append(line(70, h - 38, w - 70, h - 38, LINE, .7, .5))
    body.append(rect(0, 0, w, h, fill="#000", extra=f'filter="url(#{prefix}-grain)"'))
    desc = ("A neural field of silver nodes and crimson signals sits to the right of an italic "
            "line reading 'Curiosity is the interface.' The field is a metaphor for exploring AI, "
            "software, networks, data and health technology.")
    return doc(w, h, "SYMBIOTEX — the signal field", desc, defs, "".join(body))


# ---------------------------------------------------------------------------
# Technical constellation
# ---------------------------------------------------------------------------

CONSTELLATION = {
    "width": 1400,
    "height": 820,
    "core": (700, 410),
    "groups": [
        {
            "index": "01", "name": "PROGRAMMING", "hub": (318, 318),
            "leaves": [
                ("Python", (230, 202), 0, -18, "middle"),
                ("C", (150, 282), -16, 4, "end"),
                ("C++", (236, 402), 0, 25, "middle"),
                ("JavaScript", (462, 358), 16, 4, "start"),
            ],
        },
        {
            "index": "02", "name": "INTERFACE", "hub": (1102, 258),
            "leaves": [
                ("HTML5", (1002, 174), 0, -17, "middle"),
                ("CSS3", (1250, 212), 16, 4, "start"),
                ("React", (1120, 372), 0, 25, "middle"),
            ],
        },
        {
            "index": "03", "name": "INTELLIGENCE", "hub": (1128, 572),
            "leaves": [
                ("TensorFlow", (1278, 472), -16, 4, "end"),
                ("NumPy", (1288, 594), -16, 4, "end"),
                ("Pandas", (1148, 690), 0, 25, "middle"),
                ("Matplotlib", (962, 580), -16, 4, "end"),
            ],
        },
        {
            "index": "04", "name": "DATA", "hub": (820, 652),
            "leaves": [
                ("Oracle SQL", (758, 728), 0, 24, "middle"),
                ("Firebase", (930, 696), 16, 4, "start"),
            ],
        },
        {
            "index": "05", "name": "INSTRUMENT", "hub": (302, 602),
            "leaves": [
                ("Git", (150, 500), 16, 4, "start"),
                ("GitHub", (122, 610), 16, 4, "start"),
                ("VS Code", (202, 724), 0, 24, "middle"),
                ("Jupyter Notebook", (390, 738), 16, 4, "start"),
                ("Tableau", (520, 632), 16, 4, "start"),
                ("Power BI", (430, 518), 16, 4, "start"),
            ],
        },
    ],
}
TECHNOLOGIES = [leaf[0] for group in CONSTELLATION["groups"] for leaf in group["leaves"]]


def _constellation_node(x: float, y: float, name: str, dx: float, dy: float,
                        anchor: str) -> str:
    return (
        f'<g transform="translate({n(x)} {n(y)})">'
        f'<path d="M-8 0H8M0 -8V8" stroke="{SILVER_DIM}" stroke-width=".6" opacity=".3"/>'
        f'<circle r="4.8" fill="#000" stroke="{SILVER}" stroke-width=".75" opacity=".72"/>'
        f'<circle r="1.35" fill="{SILVER_BRIGHT}" opacity=".85"/>'
        '</g>'
        + label(x + dx, y + dy, name, 12, SILVER, anchor=anchor, tracking=1.0, opacity=.88)
    )


def _hub_curve(a: tuple[float, float], b: tuple[float, float], bend: float) -> str:
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    return (f"M{n(a[0])} {n(a[1])}Q{n(mx - dy * bend)} {n(my + dx * bend)} "
            f"{n(b[0])} {n(b[1])}")


def build_constellation() -> str:
    w, h = CONSTELLATION["width"], CONSTELLATION["height"]
    prefix = "arms"
    cx, cy = CONSTELLATION["core"]
    rng = random.Random(1801)
    defs, bloom = _box_glow(prefix, w, h, cx, cy, RED, .48)
    defs += (
        chrome_gradient(f"{prefix}-chrome", 0, 1)
        + linear_gradient(f"{prefix}-slit",
                          [(0, "#FFD4CF", None), (.25, "#FF6A5B", None),
                           (.7, RED, None), (1, DEEP, None)],
                          x1=0, y1=0, x2=0, y2=1)
        + glow_filter(f"{prefix}-redGlow", 7, RED, .8)
        + glow_filter(f"{prefix}-softGlow", 3, RED, .65)
        + grain_filter(f"{prefix}-grain", .85, 2, .05)
        + blur_filter(f"{prefix}-blur", 22)
    )
    body = [rect(0, 0, w, h, fill=BLACK), bloom]
    body.append(f'<g opacity=".62">{_star_field(rng, w, h, 170, 24, 1.3)}</g>')
    body.append(f'<g fill="none" stroke="{SILVER}" stroke-width=".5" opacity=".022">'
                f'{_grid(w, h, 70, 58)}</g>')
    body.append(circle(cx, cy, 245, fill=f"url(#{prefix}-bloom)", opacity=".7"))

    # Astrolabe / scientific rings.
    for r, dash, op in ((150, "3 12", .26), (248, "88 22 12 26 150 30", .24),
                        (372, "2 17", .17), (455, "1 29", .12)):
        body.append(f'<g transform="translate({cx} {cy})">'
                    f'<circle r="{r}" fill="none" stroke="{SILVER_DIM}" '
                    f'stroke-width=".65" stroke-dasharray="{dash}" opacity="{op}">'
                    '<animateTransform attributeName="transform" type="rotate" '
                    'values="-1.4;1.4;-1.4" dur="17s" repeatCount="indefinite"/>'
                    '</circle></g>')
    ticks = []
    for i in range(36):
        ang = math.tau * i / 36
        r1, r2 = 438, (450 if i % 6 else 462)
        ticks.append(f"M{n(cx + math.cos(ang) * r1)} {n(cy + math.sin(ang) * r1)}"
                     f"L{n(cx + math.cos(ang) * r2)} {n(cy + math.sin(ang) * r2)}")
    body.append(path("".join(ticks), stroke=SILVER_DIM, sw=.55, opacity=.25))

    # Connectivity: core → discipline hubs, hubs → tools, plus a few bridges.
    hubs = []
    for group in CONSTELLATION["groups"]:
        hub = group["hub"]
        hubs.append(hub)
        bend = rng.uniform(-.18, .18)
        d = _hub_curve((cx, cy), hub, bend)
        body.append(path(d, stroke=SILVER, sw=.8, opacity=.2))
        body.append(
            f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="1.1" '
            f'stroke-linecap="round" stroke-dasharray="18 420" opacity=".65">'
            f'<animate attributeName="stroke-dashoffset" values="438;0" '
            f'dur="{n(5.8 + rng.random() * 3.6)}s" begin="{n(-rng.random() * 6)}s" '
            'repeatCount="indefinite"/></path>'
        )
        for _name, pos, _dx, _dy, _anchor in group["leaves"]:
            body.append(path(_hub_curve(hub, pos, rng.uniform(-.15, .15)),
                             stroke=SILVER_DIM, sw=.7, opacity=.24))

    bridges = [
        ((150, 282), (236, 402)),       # C → C++
        ((462, 358), (1120, 372)),      # JavaScript → React
        ((1002, 174), (1250, 212)),     # HTML5 → CSS3
        ((1278, 472), (1288, 594)),     # TensorFlow → NumPy
        ((1148, 690), (962, 580)),      # Pandas → Matplotlib
        ((150, 500), (122, 610)),       # Git → GitHub
        ((520, 632), (430, 518)),       # Tableau → Power BI
        ((930, 696), (1120, 372)),      # Firebase → React
        ((820, 652), (700, 410)),       # Data → core
    ]
    for a, b in bridges:
        body.append(path(_hub_curve(a, b, .12), stroke=SILVER_DIM, sw=.55, opacity=.1,
                         extra='stroke-dasharray="3 9"'))

    # Discipline hubs.
    for group in CONSTELLATION["groups"]:
        hx, hy = group["hub"]
        body.append(
            f'<g transform="translate({n(hx)} {n(hy)})">'
            f'<path d="M0 -9L9 0 0 9 -9 0Z" fill="#000" stroke="{RED}" stroke-width="1"/>'
            f'<circle r="4" fill="none" stroke="{RED}" stroke-width=".6" opacity=".4"/>'
            f'<circle r="2" fill="{RED}" filter="url(#{prefix}-redGlow)"/>'
            '</g>'
        )
        body.append(label(hx, hy + 29, f"{group['index']} / {group['name']}", 9.2,
                          RED, "middle", 2.1, .9))

    # Tools.
    for group in CONSTELLATION["groups"]:
        for name, pos, dx, dy, anchor in group["leaves"]:
            body.append(_constellation_node(*pos, name, dx, dy, anchor))

    # Central organism: the same visual grammar as the hero sigil, reduced to
    # a core so the constellation and brand read as one system.
    body += [
        f'<g transform="translate({cx} {cy})">',
        f'<circle r="72" fill="#000" stroke="{SILVER_DIM}" stroke-width=".8" opacity=".8"/>',
        f'<circle r="58" fill="none" stroke="{RED}" stroke-width=".7" '
        f'stroke-dasharray="35 12 5 10" opacity=".5">'
        '<animateTransform attributeName="transform" type="rotate" values="0;360" '
        'dur="54s" repeatCount="indefinite"/></circle>',
        f'<path d="M0 -46 C19 -21 19 21 0 46 C-19 21 -19 -21 0 -46Z" '
        f'fill="url(#{prefix}-slit)" filter="url(#{prefix}-softGlow)" opacity=".95"/>',
        f'<path d="M0 -40 C7 -14 7 14 0 40" fill="none" stroke="{WHITE}" '
        f'stroke-width="1.2" opacity=".8"/>',
        f'<ellipse rx="50" ry="1" fill="{WHITE}" opacity=".35"/>',
        f'<circle r="2.2" fill="{WHITE}" opacity=".9" filter="url(#{prefix}-softGlow)"/>',
        '</g>',
        label(cx, cy + 92, "CORE / CURIOSITY", 8.8, SILVER, "middle", 2.3, .55),
    ]
    # Orbiting sparks.
    for i, (rad, dur, begin) in enumerate(((150, 32, 0), (248, 58, -14), (372, 82, -42))):
        body.append(
            f'<g transform="translate({cx} {cy})">'
            f'<g><animateTransform attributeName="transform" type="rotate" '
            f'values="0 0 0;360 0 0" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<circle cx="{rad}" cy="0" r="{2.2 if i == 0 else 1.5}" fill="{RED if i == 0 else SILVER}" '
            f'opacity="{.9 if i == 0 else .65}"/></g></g>'
        )

    # Editorial furniture.
    title, _ = _display("TECHNICAL ARSENAL", 31, 70, 82, SILVER, 2.2)
    body.append(title)
    body.append(label(72, 108, "FIELD MAP / 19 INSTRUMENTS / 05 DISCIPLINES",
                      9.2, DIM, tracking=2.35, opacity=.72))
    body.append(label(w - 70, 70, "NOT A PROFICIENCY SCALE", 9.2, RED, "end", 2.5, .92))
    body.append(label(w - 70, 91, "A MAP OF EXPOSURE, NOT MASTERY", 8.8, DIM, "end", 2.2, .62))
    body.append(line(70, 124, w - 70, 124, LINE, .7, .55))
    body.append(_micro_footer(w, h, "19 NODES / 05 DISCIPLINES / TOOLS ARE INSTRUMENTS",
                              "SYMBIOTEX / WE ARE VENOM."))
    body.append(rect(0, 0, w, h, fill="#000", extra=f'filter="url(#{prefix}-grain)"'))
    desc = ("A technical constellation of 19 tools arranged around a crimson core: "
            "Python, C, C++, JavaScript, HTML5, CSS3, React, TensorFlow, NumPy, Pandas, "
            "Matplotlib, Oracle SQL, Firebase, Git, GitHub, VS Code, Jupyter Notebook, "
            "Tableau and Power BI. The tools are grouped into programming, interface, "
            "intelligence, data and instrument disciplines. No proficiency ratings are implied.")
    return doc(w, h, "SYMBIOTEX — technical arsenal field map", desc, defs, "".join(body))


# ---------------------------------------------------------------------------
# Project specimen plates
# ---------------------------------------------------------------------------

PROJECTS = [
    {
        "slug": "ayushverse",
        "index": "01",
        "title": "AYUSHVERSE",
        "kind": "PORTFOLIO / WEB PLATFORM",
        "status": "LIVE / GITHUB PAGES",
        "stack": "HTML · CSS · VANILLA JS · GSAP",
        "note": "A CINEMATIC PERSONAL ARCHIVE, BUILT FROM SCRATCH.",
        "glyph": "orbit",
    },
    {
        "slug": "netpulse",
        "index": "02",
        "title": "NETPULSE",
        "kind": "NETWORK DIAGNOSTICS / SITE SURVEY",
        "status": "PUBLIC REPO / LOCAL TOOL",
        "stack": "NODE.JS · VANILLA JS · LEAFLET",
        "note": "FROM SYMPTOM TO ROOT CAUSE TO A PRACTICAL FIX.",
        "glyph": "pulse",
    },
    {
        "slug": "glucoguard",
        "index": "03",
        "title": "GLUCOGUARD-T1D",
        "kind": "HEALTH-TECH / PROGRESSIVE WEB APP",
        "status": "PUBLIC REPO / MIT LICENSE",
        "stack": "FIREBASE · VANILLA JS · CHART.JS",
        "note": "GLUCOSE, MEALS AND HYPO RISK — BUILT FOR INDIAN T1D.",
        "glyph": "glucose",
    },
]


def _plate_glyph(kind: str, prefix: str) -> str:
    parts = [
        '<g transform="translate(1328 118)">',
        '<circle r="94" fill="none" stroke="#26262C" stroke-width=".7" opacity=".55"/>',
        '<circle r="74" fill="none" stroke="#202026" stroke-width=".5" '
        'stroke-dasharray="2 11" opacity=".55"/>',
        '<path d="M-106 -66H-92M-106 -66V-52" stroke="#4B4D55" stroke-width=".8"/>',
        '<path d="M106 66H92M106 66V52" stroke="#4B4D55" stroke-width=".8"/>',
    ]
    if kind == "orbit":
        parts += [
            '<g transform="rotate(-24)"><ellipse rx="105" ry="33" fill="none" '
            'stroke="url(#plate-red)" stroke-width=".9" opacity=".55"/>'
            '<circle cx="105" cy="0" r="3" fill="#E50914">'
            '<animate attributeName="opacity" values=".35;1;.35" dur="3.6s" '
            'repeatCount="indefinite"/></circle></g>',
            '<path d="M-46 58L0 -65L46 58M-27 20H27" fill="none" '
            'stroke="url(#plate-chrome)" stroke-width="2.4" stroke-linejoin="round"/>',
            '<circle cx="0" cy="-65" r="3.2" fill="#E50914"/>',
            '<path d="M-70 82H70" stroke="#3A3C43" stroke-width=".7" opacity=".7"/>',
        ]
    elif kind == "pulse":
        parts += [
            '<path d="M-122 4H-88L-78 -17L-66 41L-53 -54L-39 30L-26 4H-8L2 -16L14 26L28 -34L42 4H122" '
            'fill="none" stroke="url(#plate-chrome)" stroke-width="2.2" '
            'stroke-linejoin="round" stroke-linecap="round"/>',
            '<circle cx="-8" cy="4" r="3.6" fill="#E50914" filter="url(#plate-glow)"/>',
            '<circle cx="-8" cy="4" r="5" fill="none" stroke="#E50914" stroke-width=".8" opacity=".25">'
            '<animate attributeName="r" values="5;23" dur="3.2s" repeatCount="indefinite"/>'
            '<animate attributeName="opacity" values=".6;0" dur="3.2s" repeatCount="indefinite"/>'
            '</circle>',
            '<path d="M-104 -52H-66M-104 -44H-82M66 52H104M84 44H104" '
            'stroke="#41434B" stroke-width=".7" opacity=".7"/>',
        ]
    else:
        parts += [
            '<path d="M0 -78C44 -18 55 16 0 72C-55 16 -44 -18 0 -78Z" fill="url(#plate-drop)" '
            'stroke="#E50914" stroke-width=".9"/>',
            '<path d="M-88 16C-58 16 -48 -10 -22 -10C10 -10 11 31 39 31C58 31 67 17 84 17" '
            'fill="none" stroke="url(#plate-chrome)" stroke-width="2.1" stroke-linecap="round"/>',
            '<circle cx="-22" cy="-10" r="2.7" fill="#E50914"/>',
            '<circle cx="39" cy="31" r="2.7" fill="#E50914"/>',
            '<path d="M0 -33V11M-22 6H22" stroke="#F7F8FA" stroke-width="1.1" opacity=".75"/>',
            '<path d="M-70 82H70" stroke="#3A3C43" stroke-width=".7" opacity=".7"/>',
        ]
    parts.append('</g>')
    return "".join(parts)


def build_project_plate(project: dict) -> str:
    w, h = 1600, 232
    prefix = "plate"
    defs = (
        linear_gradient(f"{prefix}-chrome",
                        [(0, "#F8F9FB", None), (.28, "#CFD4DB", None), (.52, "#6C727B", None),
                         (.56, "#F2F4F7", None), (.62, "#A9AFB8", None),
                         (.84, "#656B74", None), (1, "#343840", None)],
                        x1=0, y1=0, x2=0, y2=1)
        + linear_gradient(f"{prefix}-red", [(0, RED, 0), (.5, RED, 1), (1, DEEP, .2)],
                          x1=0, y1=0, x2=1, y2=0)
        + radial_gradient(f"{prefix}-drop",
                          [(0, "#4A0005", .55), (.65, "#210003", .5), (1, BLACK, 0)])
        + glow_filter(f"{prefix}-glow", 5, RED, .8)
        + linear_gradient(f"{prefix}-sheen", [(0, BLACK, 0), (.4, RED, .3), (.5, RED, .65),
                                              (.6, RED, .3), (1, BLACK, 0)],
                          x1=0, y1=0, x2=1, y2=0)
    )
    body = [rect(0, 0, w, h, fill=BLACK)]
    body.append(rect(0, 0, w, h, fill="url(#plate-red)", opacity=".035"))
    body.append(circle(1430, 100, 420, fill=f"url(#{prefix}-drop)", opacity=".65"))
    body.append(f'<g fill="none" stroke="{SILVER}" stroke-width=".55" opacity=".035">'
                f'{_grid(w, h, 80, 29)}</g>')
    body.append(line(76, 52, w - 76, 52, LINE, .7, .7))
    body.append(line(76, 204, w - 76, 204, LINE, .7, .55))
    body.append(rect(56, 52, 2, 152, fill=RED, opacity=".7"))
    body.append(label(76, 37, f"SPECIMEN {project['index']} / {project['kind']}",
                      9, DIM, tracking=2.4, opacity=.75))
    body.append(label(w - 76, 35, project["status"], 8.8, SILVER, "end", 2.0, .65))
    title, _ = _display(project["title"], 57, 76, 129, f"url(#{prefix}-chrome)", 1.4)
    body.append(title)
    body.append(label(78, 157, project["note"], 10, DIM, tracking=1.6, opacity=.78))
    body.append(label(78, 190, project["stack"], 9.5, SILVER, tracking=1.7, opacity=.55))
    body.append(_plate_glyph(project["glyph"], prefix))
    body.append(
        f'<rect x="76" y="52" width="1" height="152" fill="url(#{prefix}-sheen)" opacity=".28">'
        '<animate attributeName="x" values="76;1522;76" dur="13s" repeatCount="indefinite"/>'
        '</rect>'
    )
    body.append(brackets(w, h, 20, 32, SILVER, .17, .7))
    desc = (f"{project['title']} specimen plate. {project['kind']}. {project['note'].title()} "
            f"Stack: {project['stack']}. Status: {project['status']}.")
    return doc(w, h, f"{project['title']} — specimen {project['index']}", desc, defs, "".join(body))


# ---------------------------------------------------------------------------
# Public telemetry
# ---------------------------------------------------------------------------

def _fmt_int(value: int) -> str:
    return f"{value:,}"


def _month_labels(days: list[dict], start_x: float, step: float, y: float) -> str:
    labels = []
    last_month = ""
    seen = set()
    for i, day in enumerate(days):
        date = dt.date.fromisoformat(day["date"])
        month = date.strftime("%b").upper()
        if month != last_month and month not in seen and date.day <= 7:
            x = start_x + (i // 7) * step
            labels.append(label(x, y, month, 8.2, DIM, tracking=1.6, opacity=.7))
            seen.add(month)
        last_month = month
    return "".join(labels)


def render_telemetry(snapshot: dict) -> str:
    w, h = 1600, 660
    prefix = "tel"
    days = snapshot.get("calendar", [])
    if not days:
        raise ValueError("telemetry snapshot has no calendar data")
    start_date = dt.date.fromisoformat(days[0]["date"])
    languages = sorted(snapshot.get("languages", {}).items(), key=lambda kv: kv[1], reverse=True)
    total_bytes = sum(value for _, value in languages) or 1
    # Keep the chart to five rows, collapsing the long tail.
    if len(languages) > 5:
        shown = languages[:4]
        shown.append(("Other", sum(value for _, value in languages[4:])))
    else:
        shown = languages[:5]

    defs, bloom = _box_glow(prefix, w, h, 1180, 170, RED, .42)
    defs += (
        chrome_gradient(f"{prefix}-chrome", 0, 1)
        + linear_gradient(f"{prefix}-rule", [(0, RED, 0), (.4, RED, .9), (1, RED, 0)],
                          x1=0, y1=0, x2=1, y2=0)
        + radial_gradient(f"{prefix}-panel",
                          [(0, "#0B0B0E", .9), (.72, "#050506", .95), (1, BLACK, 1)],
                          cx=.5, cy=.5, r=.65)
        + glow_filter(f"{prefix}-glow", 6, RED, .65)
        + grain_filter(f"{prefix}-grain", .88, 2, .045)
    )
    body = [rect(0, 0, w, h, fill=BLACK), bloom]
    body.append(f'<g fill="none" stroke="{SILVER}" stroke-width=".5" opacity=".022">'
                f'{_grid(w, h, 80, 60)}</g>')
    body.append(_block_label(70, 54, "04", "PUBLIC TELEMETRY"))
    body.append(label(70, 83, "A RECORD OF PUBLIC WORK. NOT A SCOREBOARD.",
                      8.8, DIM, tracking=2.1, opacity=.66))
    body.append(label(w - 70, 54, f"SNAPSHOT / {snapshot['generated_at'][:10].replace('-', '.')}",
                      9, SILVER, "end", 2.2, .65))
    body.append(label(w - 70, 78, "GITHUB PUBLIC DATA / 53 WEEKS",
                      8.5, DIM, "end", 2.0, .55))
    body.append(line(70, 99, w - 70, 99, LINE, .7, .7))

    # KPI block.
    number, number_width = _display(_fmt_int(snapshot["contributions"]), 112, 72, 226,
                                    f"url(#{prefix}-chrome)", 1, font=ARCHIVO)
    body.append(number)
    body.append(label(76, 254, "PUBLIC CONTRIBUTIONS", 10, SILVER, tracking=2.5, opacity=.85))
    body.append(line(76, 272, 76 + max(170, number_width), 272,
                     f"url(#{prefix}-rule)", 1.2, .8))
    mini = [
        (f"{snapshot['active_days']}", "ACTIVE DAYS"),
        (f"{snapshot['tracked_days']}", "DAYS TRACKED"),
        (f"{snapshot['public_repos']}", "PUBLIC REPOS"),
    ]
    for i, (value, caption) in enumerate(mini):
        x = 76 + i * 146
        body.append(label(x, 321, value, 20, WHITE, tracking=1, opacity=.9))
        body.append(label(x, 339, caption, 8, DIM, tracking=1.7, opacity=.7))
    body.append(line(76, 365, 480, 365, LINE, .6, .45))
    body.append(label(76, 387, "NO PRIVATE CONTRIBUTIONS COUNTED.", 8.2, DIM, tracking=1.7, opacity=.55))
    body.append(label(76, 404, "NOTHING HERE IS A MEASURE OF ABILITY.", 8.2, DIM, tracking=1.7, opacity=.55))

    # Calendar grid, right.
    step = 16.2
    cell = 13
    grid_x, grid_y = 650, 150
    body.append(label(grid_x, 127, "CONTRIBUTION FIELD / 53 WEEKS", 9, SILVER, tracking=2.0, opacity=.6))
    body.append(label(w - 70, 127, "SUN → SAT", 8, DIM, "end", 1.5, .55))
    body.append(_month_labels(days, grid_x, step, 145))
    levels = ["#111114", "#300005", "#5C060B", "#A80008", "#E50914"]
    for i, day in enumerate(days):
        offset = (dt.date.fromisoformat(day["date"]) - start_date).days
        col, row = divmod(offset, 7)
        x, y = grid_x + col * step, grid_y + row * step
        level = min(4, max(0, int(day["level"])))
        extra = ""
        if level >= 3:
            extra = ('<animate attributeName="opacity" values=".72;1;.72" '
                     f'dur="{n(5 + (i % 7) * .7)}s" begin="{n(-(i % 11) * .37)}s" '
                     'repeatCount="indefinite"/>')
        body.append(f'<rect x="{n(x)}" y="{n(y)}" width="{cell}" height="{cell}" rx="2.2" '
                    f'fill="{levels[level]}" opacity="{1 if level == 0 else .95}">{extra}</rect>')
    # legend
    legend_x = w - 246
    body.append(label(legend_x, 127, "LEVEL", 8, DIM, tracking=1.2, opacity=.55))
    for i, color in enumerate(levels):
        body.append(rect(legend_x + 45 + i * 18, 119, 11, 11, fill=color, rx=2))
    body.append(label(w - 70, 270, "13 ACTIVE DAYS / 43 CONTRIBUTIONS", 8, DIM, "end", 1.6, .6))
    body.append(label(w - 70, 286, "43 PUBLIC CONTRIBUTIONS IN THE VISIBLE WINDOW", 8, DIM, "end", 1.6, .5))

    # Language mass.
    body.append(line(70, 422, w - 70, 422, LINE, .7, .5))
    body.append(label(70, 449, "LANGUAGE MASS / PUBLIC REPO BYTES", 9, SILVER, tracking=2.1, opacity=.7))
    body.append(label(660, 449, "SHARE", 8, DIM, "end", 1.7, .55))
    colors = [RED, SILVER, "#8C929A", DEEP, "#3A3D44"]
    bar_x, bar_w = 72, 420
    for i, (name, value) in enumerate(shown):
        y = 471 + i * 25
        share = value / total_bytes * 100
        width = max(2, bar_w * value / total_bytes)
        clean_name = "BATCHFILE" if name == "Batchfile" else name.upper()
        body.append(label(bar_x, y + 8, clean_name, 8.8, SILVER if i < 3 else DIM, tracking=1.6, opacity=.75))
        body.append(rect(bar_x + 120, y + 1, bar_w, 5, fill="#17171B", rx=2.5))
        body.append(rect(bar_x + 120, y + 1, width, 5, fill=colors[i], rx=2.5,
                         opacity=.9 if i < 3 else .6))
        share_text = "<0.1%" if share < .1 else f"{share:.1f}%"
        body.append(label(bar_x + 120 + bar_w + 20, y + 8, share_text, 8.5,
                          SILVER_DIM, tracking=1.1, opacity=.8))
    body.append(label(70, 596, "BYTES ARE A CRUDE PROXY. THE PROJECTS ARE THE POINT.",
                      8, DIM, tracking=1.7, opacity=.5))

    # Right column observation panel.
    panel_x = 900
    body.append(rect(panel_x, 440, w - panel_x - 70, 92, fill="#060608",
                     stroke=LINE, sw=.7, rx=0, opacity=.75))
    body.append(label(panel_x + 22, 467, "READOUT", 8.5, RED, tracking=2.3, opacity=.9))
    body.append(label(panel_x + 22, 489, "LAST PUBLIC PUSH", 8.2, DIM, tracking=1.6, opacity=.55))
    last_push = max((repo.get("pushed_at", "") for repo in snapshot.get("repos", [])), default="")
    if last_push:
        body.append(label(panel_x + 22, 510, last_push[:10].replace("-", "."), 13,
                          SILVER, tracking=2.1, opacity=.8))
    body.append(label(panel_x + 22, 522, "A PUBLIC SNAPSHOT, REFRESHED BY THE TELEMETRY WORKFLOW.",
                      7.8, DIM, tracking=1.3, opacity=.45))

    body.append(_micro_footer(w, h, "PUBLIC DATA / GITHUB API + CONTRIBUTION CALENDAR",
                              "SYMBIOTEX / TELEMETRY 001"))
    body.append(rect(0, 0, w, h, fill="#000", extra=f'filter="url(#{prefix}-grain)"'))
    desc = (f"Public GitHub telemetry for {snapshot['user']}: {snapshot['contributions']} "
            f"public contributions across {snapshot['active_days']} active days in a "
            f"{snapshot['tracked_days']}-day window, with {snapshot['public_repos']} public "
            "repositories. A contribution grid for 53 weeks and a public language-bytes chart. "
            "No private contributions or proficiency claims are included.")
    return doc(w, h, "SYMBIOTEX — public telemetry", desc, defs, "".join(body))


def build_telemetry(snapshot: dict | None = None) -> None:
    if snapshot is None:
        data_path = ROOT / "data" / "telemetry.json"
        snapshot = json.loads(data_path.read_text(encoding="utf-8"))
    write("assets/graphics/telemetry.svg", render_telemetry(snapshot))


# ---------------------------------------------------------------------------
# Local contribution-crawler fallback
# ---------------------------------------------------------------------------

def _snake_palette(dark: bool) -> dict:
    if dark:
        return {
            "bg": "#000000", "empty": "#111114", "line": "#202026",
            "text": SILVER, "dim": DIM, "deep": "#280004",
            "l1": "#3A0005", "l2": "#69070D", "l3": "#A80008", "l4": RED,
            "serpent": RED,
        }
    return {
        "bg": "#FFFFFF", "empty": "#EBEDF0", "line": "#D8DEE4",
        "text": "#1F2328", "dim": "#59636E", "deep": "#FFE8E6",
        "l1": "#FFD7D2", "l2": "#FF9E96", "l3": "#E5484D", "l4": "#8B0000",
        "serpent": "#8B0000",
    }


def build_snake(snapshot: dict, dark: bool = True) -> str:
    w, h = 1200, 280
    prefix = "snake-d" if dark else "snake-l"
    pal = _snake_palette(dark)
    days = snapshot.get("calendar", [])
    if not days:
        raise ValueError("snake requires calendar data")
    start_date = dt.date.fromisoformat(days[0]["date"])
    step, cell = 15.5, 12
    cols = max((dt.date.fromisoformat(d["date"]) - start_date).days // 7 for d in days) + 1
    grid_w = cols * step
    grid_x = (w - grid_w) / 2
    grid_y = 108
    defs = (linear_gradient(f"{prefix}-rule", [(0, RED, 0), (.5, RED, .8), (1, RED, 0)],
                            x1=0, y1=0, x2=1, y2=0))
    body = [rect(0, 0, w, h, fill=pal["bg"])]
    body.append(label(62, 40, "CONTRIBUTION CRAWLER", 9.2, pal["text"], tracking=2.8, opacity=.8))
    body.append(label(w - 62, 40, f"{snapshot['contributions']} CONTRIBUTIONS / {snapshot['active_days']} ACTIVE DAYS",
                      8.5, pal["dim"], "end", 1.9, .7))
    body.append(line(62, 58, w - 62, 58, pal["line"], .7, .7))
    body.append(label(62, 78, "PUBLIC SNAPSHOT / THE ACTION REFRESHES THIS CRAWLER DAILY",
                      8, pal["dim"], tracking=1.6, opacity=.55))
    body.append(label(w - 62, 78, "EXPLORE. EXPERIMENT. BUILD. EVOLVE.",
                      8, pal["dim"], "end", 1.6, .55))
    body.append(_month_labels(days, grid_x, step, 99))
    levels = [pal["empty"], pal["l1"], pal["l2"], pal["l3"], pal["l4"]]
    for i, day in enumerate(days):
        offset = (dt.date.fromisoformat(day["date"]) - start_date).days
        col, row = divmod(offset, 7)
        x, y = grid_x + col * step, grid_y + row * step
        level = min(4, max(0, int(day["level"])))
        extra = ""
        if level >= 3:
            extra = ('<animate attributeName="opacity" values=".65;1;.65" '
                     f'dur="{n(4 + (i % 5) * .8)}s" begin="{n(-(i % 9) * .41)}s" '
                     'repeatCount="indefinite"/>')
        body.append(f'<rect x="{n(x)}" y="{n(y)}" width="{cell}" height="{cell}" rx="2" '
                    f'fill="{levels[level]}">{extra}</rect>')
    # Serpentine filament: a readable local fallback, replaced by the action.
    snake_d = ("M70 174 C190 116 258 230 380 170 S566 108 690 170 "
               "S872 232 988 170 S1114 118 1160 144")
    body.append(f'<path d="{snake_d}" fill="none" stroke="{pal["serpent"]}" '
                f'stroke-width="1.2" stroke-linecap="round" opacity=".3"/>')
    body.append(f'<path d="{snake_d}" fill="none" stroke="{pal["serpent"]}" '
                f'stroke-width="9" stroke-linecap="round" stroke-dasharray="120 1060" opacity=".08">'
                '<animate attributeName="stroke-dashoffset" values="1180;0" dur="13s" '
                'repeatCount="indefinite"/></path>')
    body.append(f'<path d="{snake_d}" fill="none" stroke="{pal["serpent"]}" '
                f'stroke-width="2.6" stroke-linecap="round" stroke-dasharray="120 1060" opacity=".95">'
                '<animate attributeName="stroke-dashoffset" values="1180;0" dur="13s" '
                'repeatCount="indefinite"/></path>')
    body.append(f'<g><circle r="5.6" fill="{pal["serpent"]}" opacity=".98"/>'
                f'<circle cx="-1.8" cy="-1.8" r="1" fill="#FFFFFF"/>'
                f'<circle cx="1.8" cy="-1.8" r="1" fill="#FFFFFF"/>'
                f'<animateMotion dur="13s" repeatCount="indefinite" rotate="auto" '
                f'path="{snake_d}"/></g>')
    body.append(label(62, h - 38, "SYMBIOTEX / CONTRIBUTION FIELD", 8, pal["dim"], tracking=2.0, opacity=.55))
    body.append(label(w - 62, h - 38, "REFERENCE: PLATANE/SNK / SVG-ONLY WORKFLOW", 7.5,
                      pal["dim"], "end", 1.4, .45))
    body.append(line(62, h - 24, w - 62, h - 24, f"url(#{prefix}-rule)", .9, .5))
    desc = (f"A contribution calendar for {snapshot['user']} with {snapshot['contributions']} "
            "public contributions. A crimson filament crawls across the grid. This local "
            "snapshot is replaced by the GitHub Action's generated snake after the workflow runs.")
    return doc(w, h, "SYMBIOTEX — contribution crawler", desc, defs, "".join(body))


def build_snake_pair(snapshot: dict | None = None) -> None:
    if snapshot is None:
        snapshot = json.loads((ROOT / "data" / "telemetry.json").read_text(encoding="utf-8"))
    write("assets/animations/snake-dark.svg", build_snake(snapshot, True))
    write("assets/animations/snake-light.svg", build_snake(snapshot, False))


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def build() -> None:
    write("assets/animations/neural-field.svg", build_neural_field())
    write("assets/graphics/constellation.svg", build_constellation())
    for project in PROJECTS:
        write(f"assets/projects/{project['slug']}.svg", build_project_plate(project))
    build_telemetry()
    build_snake_pair()


if __name__ == "__main__":
    build()
    print("section assets written")
