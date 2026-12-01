"""Minimal, deterministic SVG construction helpers."""
from __future__ import annotations

import html
import re
from .palette import MONO, SILVER, DIM, LINE, RED, WHITE, BLACK


def n(value: float, places: int = 1) -> str:
    """Compact number formatting."""
    value = float(value)
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.{places}f}".rstrip("0").rstrip(".")


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def doc(w: int, h: int, title: str, desc: str, defs: str, body: str, extra: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="sx-title sx-desc" '
        f'shape-rendering="geometricPrecision" {extra}>'
        f'<title id="sx-title">{esc(title)}</title><desc id="sx-desc">{esc(desc)}</desc>'
        f'<defs>{defs}</defs>{body}</svg>'
    )


def label(x, y, text, size=13, fill=SILVER, anchor="start", tracking=1.8, opacity=1.0,
          weight=400, extra="", family=MONO):
    return (
        f'<text x="{n(x)}" y="{n(y)}" font-family="{family}" font-size="{n(size)}" fill="{fill}" '
        f'text-anchor="{anchor}" letter-spacing="{n(tracking)}" opacity="{n(opacity)}" '
        f'font-weight="{weight}" {extra}>{esc(text)}</text>'
    )


def line(x1, y1, x2, y2, stroke=LINE, width=1, opacity=1.0, extra=""):
    return (f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" '
            f'stroke-width="{n(width)}" opacity="{n(opacity)}" {extra}/>')


def rect(x, y, w, h, fill="none", stroke="none", sw=1, rx=0, opacity=1.0, extra=""):
    r = f' rx="{n(rx)}"' if rx else ""
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{r} fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{n(sw)}" opacity="{n(opacity)}" {extra}/>')


def circle(cx, cy, r, fill="none", stroke="none", sw=1, opacity=1.0, extra=""):
    return (f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{n(sw)}" opacity="{n(opacity)}" {extra}/>')


def path(d, fill="none", stroke="none", sw=1, opacity=1.0, extra=""):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{n(sw)}" '
            f'opacity="{n(opacity)}" {extra}/>')


def brackets(w, h, margin=22, length=34, stroke=SILVER, opacity=.28, sw=1):
    p = (f"M{margin} {margin+length}V{margin}H{margin+length}"
         f"M{w-margin-length} {margin}H{w-margin}V{margin+length}"
         f"M{w-margin} {h-margin-length}V{h-margin}H{w-margin-length}"
         f"M{margin+length} {h-margin}H{margin}V{h-margin-length}")
    return path(p, stroke=stroke, sw=sw, opacity=opacity)


def linear_gradient(gid, stops, x1=0, y1=0, x2=0, y2=1, units="objectBoundingBox", extra=""):
    body = "".join(
        f'<stop offset="{n(off)}" stop-color="{col}"'
        + (f' stop-opacity="{n(op)}"' if op is not None else "")
        + "/>"
        for off, col, op in stops
    )
    return (f'<linearGradient id="{gid}" x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" '
            f'gradientUnits="{units}" {extra}>{body}</linearGradient>')


def radial_gradient(gid, stops, cx=.5, cy=.5, r=.5, fx=None, fy=None, extra=""):
    f = f' fx="{n(fx)}" fy="{n(fy)}"' if fx is not None else ""
    body = "".join(
        f'<stop offset="{n(off)}" stop-color="{col}"'
        + (f' stop-opacity="{n(op)}"' if op is not None else "")
        + "/>"
        for off, col, op in stops
    )
    return (f'<radialGradient id="{gid}" cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"{f} {extra}>'
            f"{body}</radialGradient>")


def glow_filter(gid, blur=9, color=RED, opacity=.75, pad="40%"):
    return (
        f'<filter id="{gid}" x="-{pad}" y="-{pad}" width="{100+2*int(pad[:-1]) if pad.endswith("%") else 200}%" '
        f'height="{100+2*int(pad[:-1]) if pad.endswith("%") else 200}%">'
        f'<feGaussianBlur in="SourceGraphic" stdDeviation="{n(blur)}" result="b"/>'
        f'<feFlood flood-color="{color}" flood-opacity="{n(opacity)}" result="c"/>'
        f'<feComposite in="c" in2="b" operator="in" result="g"/>'
        f'<feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )


def blur_filter(gid, blur=16):
    return (f'<filter id="{gid}" x="-30%" y="-30%" width="160%" height="160%">'
            f'<feGaussianBlur stdDeviation="{n(blur)}"/></filter>')


def grain_filter(gid, freq=.9, octaves=2, opacity=.16):
    return (
        f'<filter id="{gid}" x="0" y="0" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="{n(freq)}" numOctaves="{octaves}" '
        'stitchTiles="stitch" result="noise"/>'
        '<feColorMatrix in="noise" type="saturate" values="0" result="mono"/>'
        f'<feComponentTransfer in="mono" result="grain"><feFuncA type="linear" slope="{n(opacity)}"/>'
        '</feComponentTransfer></filter>'
    )


def warp_filter(gid, scale=12, freq="0.004 0.008", seed=7, octaves=2):
    return (
        f'<filter id="{gid}" x="-15%" y="-15%" width="130%" height="130%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="{octaves}" '
        f'seed="{seed}" result="warp">'
        '<animate attributeName="baseFrequency" dur="18s" repeatCount="indefinite" '
        f'values="{freq};0.006 0.012;{freq}"/></feTurbulence>'
        f'<feDisplacementMap in="SourceGraphic" in2="warp" scale="{n(scale)}" '
        'xChannelSelector="R" yChannelSelector="G"/></filter>'
    )


def chrome_gradient(gid, y1=None, y2=None, angle=90):
    """A vertical liquid-chrome ramp. Uses the target shape's own bbox so the
    highlight seats correctly on glyphs, rings and signature strokes alike."""
    return linear_gradient(
        gid,
        [
            (0, "#F7F8FA", None),
            (.22, "#D3D8DF", None),
            (.43, "#7E858E", None),
            (.50, "#5B616A", None),
            (.525, "#FFFFFF", None),
            (.58, "#CED3DA", None),
            (.78, "#8A9099", None),
            (1, "#3B3F46", None),
        ],
        x1=0, y1=0, x2=0, y2=1, units="objectBoundingBox",
    )


def red_gradient(gid, y1, y2, opacity=1):
    return linear_gradient(
        gid,
        [(0, "#FF3A2A", opacity), (.4, RED, opacity), (.8, DEEP, opacity), (1, "#2B0002", opacity)],
        x1=0, y1=y1, x2=0, y2=y2, units="userSpaceOnUse",
    )


def svg_round_numbers(d: str, places=2) -> str:
    """Round every numeric token in a path string."""
    def repl(m):
        raw = m.group(0)
        try:
            return n(float(raw), places)
        except ValueError:
            return raw
    return re.sub(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", repl, d)


def micro_hud(w, h, left, right, y, opacity=.55):
    return (label(36, y, left, 10.5, SILVER, tracking=2.4, opacity=opacity)
            + label(w - 36, y, right, 10.5, SILVER, anchor="end", tracking=2.4, opacity=opacity)
            + line(36, y + 12, w - 36, y + 12, LINE, .8, .45))
