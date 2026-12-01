"""Render the SYMBIOTEX visual identity: living sigil, cinematic banner, signature."""
from __future__ import annotations

import math
import random

from .palette import (BLACK, BLOOD, DEEP, DIM, HOT, INK, LINE, MONO, PANEL,
                      RED, SILVER, SILVER_BRIGHT, SILVER_DIM, VOID, WHITE)
from .svgkit import (brackets, chrome_gradient, circle, doc, esc,
                     glow_filter, grain_filter, label, line, linear_gradient, n, path,
                     radial_gradient, rect, blur_filter, warp_filter)
from .typography import ARCHIVO, SCRIPT, SERIF
from .geometry import (catmull_rom, morph_animation, organic_tendril, smooth_open,
                       spiral_anchors, state_pair_direct)
from .util import write

# ---------------------------------------------------------------------------
# Shared defs
# ---------------------------------------------------------------------------

def _flesh_gradient(prefix: str, y1: float, y2: float) -> str:
    return linear_gradient(
        f"{prefix}-flesh",
        [
            (0, "#32343A", None),
            (.16, "#14151A", None),
            (.48, "#08080A", None),
            (.62, "#1A0508", None),
            (.82, "#3B080C", None),
            (1, "#09090B", None),
        ],
        x1=0, y1=y1, x2=0, y2=y2, units="userSpaceOnUse",
    )


def _rim_gradient(prefix: str, y1: float, y2: float) -> str:
    return linear_gradient(
        f"{prefix}-rim",
        [(0, SILVER_BRIGHT, .65), (.25, SILVER_DIM, .35), (.6, RED, .5),
         (.85, DEEP, .4), (1, "#1B1B1F", .3)],
        x1=0, y1=y1, x2=1, y2=y2, units="userSpaceOnUse",
    )


def _defs(prefix: str, w: int, h: int, chrome_top: float, chrome_bottom: float) -> str:
    return (
        chrome_gradient(f"{prefix}-chrome", chrome_top, chrome_bottom)
        + _flesh_gradient(prefix, 0, h)
        + _rim_gradient(prefix, 0, h)
        + linear_gradient(f"{prefix}-vein",
                          [(0, "#FF6A5F", .9), (.25, RED, .9), (.7, DEEP, .8), (1, "#2A0002", .2)],
                          x1=0, y1=0, x2=1, y2=1)
        + radial_gradient(f"{prefix}-core",
                          [(0, "#26282D", None), (.35, "#111216", None),
                           (.7, "#060608", None), (1, "#000000", None)],
                          cx=.42, cy=.34, r=.7)
        + radial_gradient(f"{prefix}-coreGlow",
                          [(0, RED, .7), (.22, DEEP, .35), (.55, "#2A0003", .12),
                           (1, BLACK, 0)], cx=.5, cy=.5, r=.5)
        + radial_gradient(f"{prefix}-bloom",
                          [(0, "#6E0008", .55), (.25, "#3E0004", .28),
                           (.6, "#180002", .1), (1, BLACK, 0)], cx=.5, cy=.5, r=.5)
        + linear_gradient(f"{prefix}-sheen",
                          [(0, "#FFFFFF", 0), (.35, "#FFFFFF", .6),
                           (.5, "#FFFFFF", .98), (.65, "#FFFFFF", .6), (1, "#FFFFFF", 0)],
                          x1=0, y1=0, x2=1, y2=0)
        + linear_gradient(f"{prefix}-slit",
                          [(0, "#FFD7D2", .95), (.12, "#FF5B4C", .95),
                           (.5, RED, .9), (.9, DEEP, .9), (1, "#2A0003", .9)],
                          x1=0, y1=0, x2=0, y2=1)
        + glow_filter(f"{prefix}-redGlow", 8, RED, .8)
        + glow_filter(f"{prefix}-softGlow", 3.5, RED, .65)
        + blur_filter(f"{prefix}-bigBlur", 55)
        + grain_filter(f"{prefix}-grain", .82, 2, .14)
        + warp_filter(f"{prefix}-warp", 9, "0.003 0.007", 4, 2)
    )


# ---------------------------------------------------------------------------
# Organic tendril layers
# ---------------------------------------------------------------------------

def tendril_svg(t: dict, index: int, prefix: str, dur: float, begin: float,
                hot: bool = False, rim_opacity: float = .42, glow: bool = False,
                morph: bool = False) -> str:
    """A chrome-rimmed organic body plus a travelling bioluminescent signal.

    Only a handful of tendrils carry the expensive `d` interpolation; the rest
    are static ribbons whose vein pulses and the scene's global motion make them
    feel alive. This keeps the animated SVG readable and small.
    """
    common = 'stroke-linecap="round" stroke-linejoin="round"'
    out = [f'<g class="tendril" data-i="{index}">']
    if morph:
        out.append(
            f'<path d="{t["a"]}" fill="url(#{prefix}-flesh)" stroke="url(#{prefix}-rim)" '
            f'stroke-width=".8" opacity="{n(rim_opacity + .55)}" {common}>'
            + morph_animation(t["a"], t["b"], dur, begin)
            + '</path>'
        )
    else:
        tid = f"{prefix}-t{index}"
        out.append(
            f'<path id="{tid}" d="{t["a"]}" fill="url(#{prefix}-flesh)" stroke="url(#{prefix}-rim)" '
            f'stroke-width=".8" opacity="{n(rim_opacity + .55)}" {common}><animateTransform '
            f'attributeName="transform" type="rotate" values="-0.35;0.35;-0.35" dur="{n(dur * 1.5)}s" '
            f'begin="{n(begin)}s" repeatCount="indefinite" additive="sum"/></path>'
        )
    pulse_color = HOT if hot else RED
    out.append(
        f'<path d="{t["va"]}" fill="none" stroke="{pulse_color}" stroke-width="{n(1.1 if not hot else 1.5)}" '
        f'stroke-dasharray="22 420" opacity=".8" {common}>'
        f'<animate attributeName="stroke-dashoffset" values="442;0" dur="{n(dur * .72)}s" '
        f'begin="{n(begin - 1.4)}s" repeatCount="indefinite"/>'
        '</path>'
    )
    out.append("</g>")
    return "".join(out)


def _particle(x, y, r, color, dur, begin, drift=16, opacity=.55):
    return (
        f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{color}" opacity="0">'
        f'<animate attributeName="opacity" values="0;{n(opacity)};0" keyTimes="0;.22;1" '
        f'dur="{n(dur)}s" begin="{n(begin)}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{n(y)};{n(y - drift)};{n(y - drift * .35)}" '
        f'dur="{n(dur)}s" begin="{n(begin)}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cx" values="{n(x)};{n(x + drift * .5)};{n(x + drift)}" '
        f'dur="{n(dur * 1.4)}s" begin="{n(begin)}s" repeatCount="indefinite"/>'
        '</circle>'
    )


# ---------------------------------------------------------------------------
# The living sigil
# ---------------------------------------------------------------------------

def sigil(prefix: str, cx: float, cy: float, scale: float, compact: bool = False,
          animate: bool = True) -> tuple[str, str]:
    """Return (defs_fragment, body_fragment) for the SYMBIOTEX organism mark."""
    rng = random.Random(117)
    defs = []
    body = []

    # Backlight and halo
    body.append(circle(cx, cy, 280 * scale, fill=f"url(#{prefix}-bloom)", opacity=".9"))
    body.append(
        circle(cx, cy, 158 * scale, fill="none", stroke=RED, sw=.7, opacity=".22")
    )

    # Orbiting dust / spores
    for i in range(18):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(95, 300) * scale
        x = cx + math.cos(ang) * rad
        y = cy + math.sin(ang) * rad
        col = RED if i % 4 == 0 else SILVER_DIM
        body.append(_particle(x, y, rng.choice([.7, .9, 1.2]) * scale,
                              col, rng.choice([6, 8, 12]), -rng.uniform(0, 8),
                              drift=18 * scale, opacity=.35 if col == SILVER_DIM else .6))

    # Concentric scientific arcs
    ring_rot = ('<animateTransform attributeName="transform" type="rotate" '
                'values="-2;2;-2" dur="12s" repeatCount="indefinite"/>') if animate else ""
    body.append(
        f'<g transform="translate({n(cx)} {n(cy)})" opacity=".55">'
        f'<g>{ring_rot}'
        f'<circle r="{n(205 * scale)}" fill="none" stroke="{SILVER_DIM}" stroke-width=".7" '
        f'stroke-dasharray="84 22 12 24 140 30" opacity=".32"/>'
        f'<circle r="{n(232 * scale)}" fill="none" stroke="{SILVER_DIM}" stroke-width=".55" '
        f'stroke-dasharray="2 12" opacity=".34"/>'
        '</g></g>'
    )
    # Cardinal ticks
    ticks = []
    for i in range(24):
        ang = math.tau * i / 24
        r1, r2 = 216 * scale, (222 if i % 6 else 230) * scale
        ticks.append(f'M{n(cx + math.cos(ang) * r1)} {n(cy + math.sin(ang) * r1)}'
                     f'L{n(cx + math.cos(ang) * r2)} {n(cy + math.sin(ang) * r2)}')
    body.append(path("".join(ticks), stroke=SILVER_DIM, sw=.7, opacity=.34))

    # Rear tendrils: full spiral, asymmetric, longer on the left to suggest reach.
    rear = []
    angles = [-176, -150, -122, -94, -66, -38, -12, 18, 46, 74, 104, 136, 158]
    for i, deg in enumerate(angles):
        ang = math.radians(deg)
        length = (190 + 52 * math.sin(i * 1.7)) * scale
        if i in (0, 1, 2, 11, 12):
            length *= 1.14
        start_r = (44 + (i % 3) * 7) * scale
        turns = .22 + .06 * ((i * 7) % 5)
        a = spiral_anchors(cx, cy, ang, start_r, length, turns, .15 * math.sin(i), rng, 6)
        b = []
        for j, (x, y) in enumerate(a):
            vx, vy = x - cx, y - cy
            theta = ang + .05 * math.sin(j * 1.3 + i)
            rr = math.hypot(vx, vy) * (1 + .018 * math.cos(j + i))
            b.append((cx + math.cos(theta + j * .004) * rr,
                      cy + math.sin(theta + j * .004) * rr))
        d0, d1, v0, v1 = state_pair_direct(a, b, 25 * scale, samples=14, tip_width=.8)
        t = {"a": d0, "b": d1, "va": v0, "vb": v1, "width": 25 * scale}
        dur = 8 if i % 3 else 12
        begin = -((i * .73) % dur)
        rear.append(tendril_svg(t, i, prefix, dur, begin, hot=(i % 5 == 3),
                                rim_opacity=.25, glow=(i % 4 == 0),
                                morph=i in (0, 6, 12)))
    body.append(''.join(rear))

    # Central core
    core = [
        f'<g transform="translate({n(cx)} {n(cy)})">',
        f'<circle r="{n(82 * scale)}" fill="url(#{prefix}-coreGlow)" opacity=".85"/>',
        f'<circle r="{n(68 * scale)}" fill="url(#{prefix}-core)" stroke="{SILVER_DIM}" '
        f'stroke-width="{n(.8 * scale)}" opacity=".98"/>',
        f'<circle r="{n(69 * scale)}" fill="none" stroke="{WHITE}" stroke-width="{n(.5 * scale)}" '
        f'opacity=".18"/>',
        f'<circle r="{n(55 * scale)}" fill="none" stroke="{RED}" stroke-width="{n(.9 * scale)}" '
        f'stroke-dasharray="34 12 4 9" opacity=".5">'
        '<animateTransform attributeName="transform" type="rotate" values="0;360" dur="48s" '
        'repeatCount="indefinite"/></circle>',
        '<g>',
    ]
    if animate:
        core.append('<animateTransform attributeName="transform" type="scale" '
                    'values="1 1;1 1;1 .08;1 1;1 1" keyTimes="0;.72;.76;.80;1" dur="9s" '
                    'repeatCount="indefinite"/>')
    core += [
        f'<path d="M0 {-52 * scale} C{n(22 * scale)} {-24 * scale} {n(22 * scale)} {24 * scale} 0 {52 * scale} '
        f'C{n(-22 * scale)} {24 * scale} {n(-22 * scale)} {-24 * scale} 0 {-52 * scale} Z" '
        f'fill="url(#{prefix}-slit)" filter="url(#{prefix}-softGlow)" opacity=".98"/>',
        f'<path d="M0 {-46 * scale} C{n(8 * scale)} {-16 * scale} {n(8 * scale)} {16 * scale} 0 {46 * scale}" '
        f'fill="none" stroke="{WHITE}" stroke-width="{n(1.4 * scale)}" opacity=".85"/>',
        '</g>',
        f'<ellipse rx="{n(48 * scale)}" ry="{n(1.2 * scale)}" fill="{WHITE}" opacity=".55"/>',
        f'<ellipse rx="{n(95 * scale)}" ry="{n(1 * scale)}" fill="{RED}" opacity=".26" '
        f'filter="url(#{prefix}-softGlow)"/>',
        '</g>',
    ]
    body.append("".join(core))

    # Foreground tendrils crossing the rim of the core.
    fore = []
    for i, deg in enumerate([-158, -104, -52, 22, 76, 128, 172]):
        ang = math.radians(deg + 4)
        start_r = 30 * scale
        a = spiral_anchors(cx, cy, ang, start_r, (118 + 18 * math.sin(i * 2)) * scale,
                           .12, .1, rng, 5)
        b = []
        for j, (x, y) in enumerate(a):
            vx, vy = x - cx, y - cy
            theta = math.atan2(vy, vx) + .035 * math.sin(j + i)
            rr = math.hypot(vx, vy) * (1 + .02 * math.cos(j * 1.4 + i))
            b.append((cx + math.cos(theta) * rr, cy + math.sin(theta) * rr))
        d0, d1, v0, v1 = state_pair_direct(a, b, 17 * scale, samples=12, tip_width=.6)
        t = {"a": d0, "b": d1, "va": v0, "vb": v1, "width": 17 * scale}
        fore.append(tendril_svg(t, 30 + i, prefix, 8 if i % 2 else 12,
                                -((i * 1.1) % 8), hot=(i % 3 == 0), rim_opacity=.3,
                                morph=i in (1,)))
    body.append(''.join(fore))

    # A red kernel, tiny halo.
    body.append(
        circle(cx, cy, 2.4 * scale, fill=WHITE, opacity=.9, extra=f'filter="url(#{prefix}-softGlow)"')
    )
    return "".join(defs), "".join(body)


def sigil_svg(animate: bool = True, size: int = 900) -> str:
    prefix = "sig"
    cx, cy = size / 2, size / 2 - 14
    defs = _defs(prefix, size, size, 120, 780)
    defs += (
        radial_gradient(f"{prefix}-bg",
                        [(0, "#160003", .9), (.55, "#060506", .95), (1, BLACK, 1)], cx=.5, cy=.5, r=.6)
        + f'<filter id="{prefix}-grain2"><feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="linear" slope=".07"/></feComponentTransfer></filter>'
    )
    _, mark = sigil(prefix, cx, cy, 2.15, compact=True, animate=animate)
    body = (
        rect(0, 0, size, size, fill=f"url(#{prefix}-bg)")
        + f'<g opacity=".6">{circle(cx, cy, 330, fill="none", stroke=LINE, sw=.8)}'
          f'{circle(cx, cy, 360, fill="none", stroke=LINE, sw=.5, extra="stroke-dasharray=\'2 14\'")}</g>'
        + mark
        + label(cx, 852, "SYMBIOTEX", 22, SILVER, "middle", 11, .9, 500)
        + label(cx, 878, "WE ARE VENOM.", 10.5, RED, "middle", 5.2, .9)
        + rect(0, 0, size, size, fill="#000", extra=f'filter="url(#{prefix}-grain2)"')
        + brackets(size, size, 26, 40, SILVER, .2, .8)
    )
    title = "SYMBIOTEX living sigil"
    desc = ("An original symbiote mark: a chrome-black organism coiled around a crimson core. "
            "Its tendrils breathe, the central slit blinks, and spores drift through the field.")
    return doc(size, size, title, desc, defs, body)


# ---------------------------------------------------------------------------
# Cinematic banner
# ---------------------------------------------------------------------------

HERO_W, HERO_H = 1600, 560
WORD = "SYMBIOTEX"
WORD_SIZE = 140
WORD_X = 96
WORD_BASELINE = 292


def _wordmark_defs(prefix: str) -> tuple[str, float]:
    d, width = ARCHIVO.path(WORD, WORD_SIZE, 0, 0, tracking=2.2)
    return f'<path id="{prefix}-wm-path" d="{d}"/>', width


def _tagline(x: float, y: float) -> str:
    d, width = SERIF.path("We are Venom", 64, x, y, tracking=0.2)
    dot_d, dot_w = SERIF.path(".", 64, x + width, y)
    return (
        f'<path d="{d}" fill="url(#hero-tagline)" opacity=".98"/>'
        f'<path d="{dot_d}" fill="{RED}" filter="url(#hero-redGlow)"/>'
        f'<path d="M{n(x)} {n(y + 17)} C{n(x + width * .3)} {n(y + 21)} {n(x + width * .7)} {n(y + 13)} {n(x + width + dot_w + 4)} {n(y + 15)}" '
        f'fill="none" stroke="url(#hero-rule)" stroke-width="1.2" opacity=".7">'
        f'<animate attributeName="stroke-dashoffset" values="480;0" dur="6s" begin="-2s" repeatCount="indefinite"/>'
        '</path>'
    )


def build_hero() -> str:
    prefix = "hero"
    w, h = HERO_W, HERO_H
    defs = _defs(prefix, w, h, 160, 360)
    wm_path, wm_w = _wordmark_defs(prefix)
    defs += wm_path
    defs += (
        linear_gradient(f"{prefix}-rule", [(0, RED, 0), (.4, RED, .75), (1, DEEP, 0)],
                        x1=0, y1=0, x2=1, y2=0)
        + linear_gradient(f"{prefix}-horizon", [(0, "#000", 0), (.5, "#3B0005", .55), (1, "#000", 0)],
                          x1=0, y1=0, x2=1, y2=0)
        + linear_gradient(f"{prefix}-tagline",
                          [(0, "#FFFFFF", None), (.5, "#E4E8ED", None), (1, "#9BA1A9", None)],
                          x1=0, y1=0, x2=0, y2=1)
        + f'<mask id="{prefix}-wm-mask" maskUnits="userSpaceOnUse" x="-200" y="-240" width="1500" height="420">'
          f'<use href="#{prefix}-wm-path" xlink:href="#{prefix}-wm-path" fill="#fff"/></mask>'
    )

    body = [rect(0, 0, w, h, fill=BLACK)]

    # Background atmosphere
    body.append(circle(1310, 250, 520, fill=f"url(#{prefix}-bloom)", opacity=".95"))
    body.append(circle(1310, 250, 410, fill=f"url(#{prefix}-bloom)", opacity=".45"))
    grid = "".join(
        f'<path d="M{x} 0V{h}"/>' for x in range(0, w + 1, 80)
    ) + "".join(f'<path d="M0 {y}H{w}"/>' for y in range(0, h + 1, 56))
    body.append(f'<g fill="none" stroke="{SILVER}" stroke-width=".55" opacity=".032">{grid}</g>')
    body.append(line(0, 134, 1600, 134, LINE, .7, .25))
    body.append(rect(0, h - 66, w, 66, fill="#030304", opacity=".8"))

    # Far background tendrils, reaching in from the edge.
    rng = random.Random(803)
    far = []
    for i, (bx, by, ang) in enumerate([(1600, 80, math.pi * .84), (1600, 510, -math.pi * .84),
                                       (1590, 300, math.pi), (1480, -20, math.pi * .62)]):
        t = organic_tendril(rng, (bx, by), ang, 500, 34, curl=.22, wobble=.14, segments=5, samples=12)
        far.append(tendril_svg(t, 70 + i, prefix, 12, -(i * 1.7), hot=False, rim_opacity=.12, glow=False))
    body.append(f'<g opacity=".22" filter="url(#{prefix}-warp)">{"".join(far)}</g>')

    # The organism
    _, mark = sigil(prefix, 1320, 268, 1.03)
    body.append(mark)

    # Hairline frame and coordinates
    body.append(brackets(w, h, 22, 44, SILVER, .24, .8))
    body.append(label(36, 52, "SX // ORGANISM 001", 10.5, DIM, tracking=3.2, opacity=.85))
    body.append(label(36, 74, "LIVE SPECIMEN / NON-HUMAN INTERFACE", 9.5, DIM, tracking=2.4, opacity=.55))
    body.append(label(w - 36, 52, "WE ARE VENOM.", 10.5, RED, "end", 3.2, .95))
    body.append(label(w - 36, 74, "HOST COMPATIBLE / EVOLVING", 9.5, DIM, "end", 2.4, .55))

    # Wordmark
    body.append(
        f'<g transform="translate({WORD_X} {WORD_BASELINE})">'
        f'<use href="#{prefix}-wm-path" xlink:href="#{prefix}-wm-path" fill="none" stroke="{RED}" '
        f'stroke-width="11" filter="url(#{prefix}-redGlow)" opacity=".34">'
        '<animate attributeName="opacity" values=".18;.46;.18" dur="6s" repeatCount="indefinite"/>'
        '</use>'
        f'<use href="#{prefix}-wm-path" xlink:href="#{prefix}-wm-path" fill="#040405" transform="translate(3 4)" opacity=".9"/>'
        f'<use href="#{prefix}-wm-path" xlink:href="#{prefix}-wm-path" fill="url(#{prefix}-chrome)"/>'
        f'<use href="#{prefix}-wm-path" xlink:href="#{prefix}-wm-path" fill="none" stroke="{WHITE}" stroke-width=".7" opacity=".22"/>'
        # moving specular sweep
        f'<g mask="url(#{prefix}-wm-mask)"><rect x="-360" y="-170" width="120" height="360" fill="url(#{prefix}-sheen)" opacity=".85" transform="skewX(-18)">'
        '<animateTransform attributeName="transform" type="translate" values="-120 0;1250 0;1250 0" keyTimes="0;.62;1" dur="12s" repeatCount="indefinite"/>'
        '</rect></g>'
        '</g>'
    )
    # A fine red filament tracing the wordmark once per cycle.
    body.append(
        f'<g transform="translate({WORD_X} {WORD_BASELINE})" mask="url(#{prefix}-wm-mask)">'
        f'<rect x="-60" y="-160" width="2" height="320" fill="{HOT}" opacity=".9">'
        '<animateTransform attributeName="transform" type="translate" values="0 0;1160 0" dur="12s" '
        'repeatCount="indefinite"/></rect></g>'
    )

    # Editorial micro-structure
    body.append(rect(WORD_X, 170, 52, 1.4, fill=RED))
    body.append(label(WORD_X + 66, 176, "HUMAN / MACHINE SYMBIOSIS", 9.5, DIM, tracking=2.5, opacity=.8))
    body.append(_tagline(WORD_X + 4, 390))
    body.append(line(WORD_X + 4, 432, WORD_X + 520, 432, LINE, .8, .55))

    body.append(label(WORD_X + 4, 462,
                      "AYUSH AMOL NAVALE  /  IT STUDENT  /  AI + SOFTWARE",
                      12.5, SILVER, tracking=2.1, opacity=.82))
    body.append(label(WORD_X + 4, 486,
                      "PUNE, INDIA  /  EXPLORE. EXPERIMENT. BUILD. EVOLVE.",
                      10.5, DIM, tracking=1.9, opacity=.72))

    # HUD
    body.append(line(36, 512, w - 36, 512, LINE, .8, .5))
    body.append(label(36, 536, "HOST // SYMBIOTEX01", 10, SILVER, tracking=2.3, opacity=.6))
    body.append(label(w - 36, 536, "STATE // EVOLVING", 10, SILVER, "end", 2.3, .6))
    body.append(
        f'<circle cx="778" cy="533" r="2.6" fill="{RED}"><animate attributeName="opacity" '
        'values=".25;1;.25" dur="3s" repeatCount="indefinite"/></circle>'
    )
    body.append(label(794, 536, "SYMBIOTIC LINK ACTIVE", 9.5, DIM, tracking=2.1, opacity=.7))

    # Bottom red horizon whisper
    body.append(rect(0, h - 3, w, 3, fill=f"url(#{prefix}-horizon)", opacity=".8"))
    body.append(rect(0, h - 2, 420, 2, fill=RED, opacity=".35"))
    # Grain
    body.append(rect(0, 0, w, h, fill="#000", extra=f'filter="url(#{prefix}-grain)"'))

    title = "SYMBIOTEX — WE ARE VENOM."
    desc = ("Cinematic black banner. A chrome-black symbiote organism coils around a crimson core on "
            "the right, sending tendrils through the dark toward the metallic SYMBIOTEX wordmark. "
            "The tagline reads: We are Venom. The host is Ayush Amol Navale, an IT student working in AI and software.")
    return doc(w, h, title, desc, defs, "".join(body))


# ---------------------------------------------------------------------------
# Divider
# ---------------------------------------------------------------------------

def build_divider() -> str:
    w, h = 1600, 54
    defs = (
        linear_gradient("d-line", [(0, SILVER, 0), (.2, SILVER, .35), (.5, SILVER, .55),
                                   (.8, SILVER, .35), (1, SILVER, 0)],
                        x1=0, y1=0, x2=1, y2=0)
        + linear_gradient("d-red", [(0, RED, 0), (.5, RED, .95), (1, RED, 0)],
                          x1=0, y1=0, x2=1, y2=0)
        + glow_filter("d-glow", 4, RED, .8)
    )
    body = [
        rect(0, 0, w, h, fill=BLACK),
        line(40, 26, w - 40, 26, "url(#d-line)", .8, .8),
        f'<g transform="translate(800 26)">'
        f'<path d="M0 -9L9 0 0 9 -9 0Z" fill="#000" stroke="{RED}" stroke-width="1.3"/>'
        f'<path d="M0 -3.5L3.5 0 0 3.5 -3.5 0Z" fill="{RED}" filter="url(#d-glow)">'
        '<animate attributeName="opacity" values=".35;1;.35" dur="3s" repeatCount="indefinite"/>'
        '</path></g>',
        f'<rect x="650" y="24.9" width="300" height="1.6" fill="url(#d-red)" opacity=".8">'
        '<animate attributeName="x" values="650;1050;650" dur="9s" repeatCount="indefinite"/></rect>',
    ]
    # tiny organic drips
    for i, x in enumerate((220, 400, 1000, 1180, 1380)):
        hh = 6 + (i * 5) % 12
        body.append(
            f'<path d="M{x} 26 C{x - 2} {26 + hh * .4} {x + 2} {26 + hh * .8} {x} {26 + hh}" '
            f'fill="none" stroke="{SILVER_DIM}" stroke-width="1.2" opacity=".3" stroke-linecap="round">'
            f'<animate attributeName="d" dur="{5 + i}s" repeatCount="indefinite" '
            f'values="M{x} 26 C{x - 2} {26 + hh * .4} {x + 2} {26 + hh * .8} {x} {26 + hh};'
            f'M{x} 26 C{x + 2} {26 + hh * .4} {x - 2} {26 + hh * .9} {x} {26 + hh * 1.4};'
            f'M{x} 26 C{x - 2} {26 + hh * .4} {x + 2} {26 + hh * .8} {x} {26 + hh}"/></path>'
        )
    desc = "A fine silver rule with a crimson nucleus and living drips."
    return doc(w, h, "SYMBIOTEX section divider", desc, defs, "".join(body))


# ---------------------------------------------------------------------------
# Closing signature
# ---------------------------------------------------------------------------

def build_signature() -> str:
    w, h = 1600, 420
    prefix = "sig2"
    defs = _defs(prefix, w, h, 70, 340)
    sig_d, sig_w = SCRIPT.path("Ayush Navale", 132, 0, 0, tracking=1)
    # The signature is offset by group transform below. The mask lives in the
    # translated group's local space, so it must start above the baseline.
    defs += (
        f'<path id="{prefix}-name" d="{sig_d}"/>'
        + f'<mask id="{prefix}-write" maskUnits="userSpaceOnUse" x="-20" y="-230" width="700" height="360">'
        + f'<rect x="-20" y="-230" width="0" height="360" fill="#fff">'
        + '<animate attributeName="width" values="0;0;660;660;0" keyTimes="0;.08;.55;.88;1" '
          'dur="12s" repeatCount="indefinite"/></rect></mask>'
        + linear_gradient(f"{prefix}-rule", [(0, RED, 0), (.3, RED, .8), (.7, RED, .8), (1, RED, 0)],
                          x1=0, y1=0, x2=1, y2=0)
    )
    body = [rect(0, 0, w, h, fill=BLACK)]
    body.append(circle(800, 190, 430, fill=f"url(#{prefix}-bloom)", opacity=".55"))
    body.append(rect(0, 0, w, h, fill="#000", extra=f'filter="url(#{prefix}-grain)"'))

    rng = random.Random(44)
    for i, x in enumerate((80, 152, 1440, 1510)):
        t = organic_tendril(rng, (x, h + 10), -math.pi / 2, 230, 20, curl=.35, wobble=.18, segments=4)
        body.append(tendril_svg(t, 80 + i, prefix, 12, -i * 1.2, rim_opacity=.2, glow=False))
    back_tendrils = []
    for i in (-1, 0, 1):
        t = organic_tendril(random.Random(9 + i), (w / 2, h + 30), -math.pi / 2, 240, 38,
                            curl=.2, wobble=.1, segments=4)
        back_tendrils.append(tendril_svg(t, 90 + i, prefix, 12, -i, rim_opacity=.1))
    body.append(f'<g opacity=".32" filter="url(#{prefix}-warp)">'
                + "".join(back_tendrils) + "</g>")

    body.append(label(800, 64, "END TRANSMISSION // BEGIN ANOTHER", 10, DIM, "middle", 3.6, .65))
    sig_x = 800 - sig_w / 2
    body.append(
        f'<g transform="translate({n(sig_x)} 222)" mask="url(#{prefix}-write)">'
        f'<use href="#{prefix}-name" xlink:href="#{prefix}-name" fill="url(#{prefix}-chrome)"/>'
        f'<use href="#{prefix}-name" xlink:href="#{prefix}-name" fill="none" stroke="{WHITE}" stroke-width=".5" opacity=".35"/>'
        '</g>'
    )
    underline_x = sig_x - 40
    underline_w = sig_w + 80
    body.append(
        f'<path d="M{n(underline_x)} 276 C{n(underline_x + underline_w * .3)} 262 '
        f'{n(underline_x + underline_w * .7)} 292 {n(underline_x + underline_w)} 270" '
        f'fill="none" stroke="url(#{prefix}-rule)" '
        f'stroke-width="1.2" stroke-dasharray="{n(underline_w + 10)}" stroke-dashoffset="{n(underline_w + 10)}" opacity=".8">'
        f'<animate attributeName="stroke-dashoffset" values="{n(underline_w + 10)};0;0;{n(underline_w + 10)}" keyTimes="0;.52;.9;1" '
        'dur="12s" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.2;.88;1" dur="12s" '
        'repeatCount="indefinite"/></path>'
    )
    body.append(
        f'<circle cx="{n(sig_x + sig_w + 20)}" cy="218" r="3" fill="{RED}" opacity=".9">'
        '<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.78;.82;.93;1" '
        'dur="12s" repeatCount="indefinite"/></circle>'
    )
    body.append(label(800, 310, "WE ARE VENOM.", 12, RED, "middle", 6.5, .9))
    body.append(label(800, 334, "WE ARE SYMBIOTEX.", 10, DIM, "middle", 5.2, .65))
    body.append(label(800, 388, "EXPLORE.  EXPERIMENT.  BUILD.  EVOLVE.", 9.5, SILVER_DIM, "middle", 3.8, .7))
    body.append(line(560, 360, 1040, 360, LINE, .8, .45))
    body.append(brackets(w, h, 22, 34, SILVER, .18, .8))
    body.append(rect(0, h - 2, w, 2, fill=RED, opacity=".35"))
    desc = ("Animated silver signature reading Ayush Navale, drawn by a travelling mask, "
            "above the lines WE ARE VENOM and WE ARE SYMBIOTEX.")
    return doc(w, h, "Ayush Navale — closing signature", desc, defs, "".join(body))


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def build() -> None:
    write("assets/banner/hero.svg", build_hero())
    write("assets/logo/symbiotex-sigil.svg", sigil_svg(True))
    write("assets/logo/symbiotex-sigil-static.svg", sigil_svg(False))
    write("assets/graphics/divider.svg", build_divider())
    write("assets/animations/signature.svg", build_signature())


if __name__ == "__main__":
    build()
    print("brand assets written")
