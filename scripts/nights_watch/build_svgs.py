#!/usr/bin/env python3
"""Build self-contained animated & crisp vector SVGs for SymbioteX01 — The Night's Watch.

Generates:
  - assets/graphics/nw-divider.svg
  - assets/terminal/watchtower-terminal.svg
  - assets/technologies/watchers-arsenal.svg
  - assets/archives/royal-archives.svg
  - assets/contributions/war-records.svg
  - assets/contributions/lands-beyond-the-wall.svg
  - assets/animations/watch-crawler-dark.svg
  - assets/animations/watch-crawler-light.svg
  - assets/hero/seal-github.svg
  - assets/hero/seal-portfolio.svg
  - assets/hero/seal-email.svg
  - assets/hero/closing-crest.svg

Zero external fetches, zero <script>, zero <foreignObject>, zero data:image URIs.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"

# Night's Watch palette
OBS = "#050609"
MID = "#080E19"
PANEL = "#0A1220"
STEEL = "#8396A8"
ICE = "#55D6FF"
MOON = "#E7EDF4"
SILVER = "#9AA7B5"
RED = "#9B2636"
RED_HI = "#C94456"
AMBER = "#E89C4E"
GREEN = "#6EE7B7"


def _write(rel: str, svg: str) -> None:
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(svg, encoding="utf-8")
    print(f"{rel}: {p.stat().st_size / 1024:.1f} KB")


def _esc(s: str) -> str:
    return html.escape(s, quote=True)


def _corner_brackets(w: int, h: int, pad: int = 1, ln: int = 18, color: str = ICE) -> str:
    return f"""
    <path d="M {pad} {pad+ln} L {pad} {pad} L {pad+ln} {pad}
             M {w-pad-ln} {pad} L {w-pad} {pad} L {w-pad} {pad+ln}
             M {pad} {h-pad-ln} L {pad} {h-pad} L {pad+ln} {h-pad}
             M {w-pad-ln} {h-pad} L {w-pad} {h-pad} L {w-pad} {h-pad-ln}"
          fill="none" stroke="{color}" stroke-width="1.8" stroke-opacity="0.82"/>"""


# ---------------------------------------------------------------------------
# 1. Ornate Night's Watch Divider
# ---------------------------------------------------------------------------

def build_divider() -> None:
    w, h = 900, 38
    cx, cy = w / 2, h / 2
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
  <title>Night's Watch section divider</title>
  <desc>Engraved steel divider with a central pulsing ice-blue diamond sigil.</desc>
  <defs>
    <linearGradient id="nwDivL" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{STEEL}" stop-opacity="0"/>
      <stop offset="65%" stop-color="{STEEL}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{ICE}" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="nwDivR" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{ICE}" stop-opacity="0.9"/>
      <stop offset="35%" stop-color="{STEEL}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{STEEL}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .pulse {{ animation: nwPulse 3.6s ease-in-out infinite; transform-origin: {cx}px {cy}px; }}
      @keyframes nwPulse {{ 0%,100% {{ opacity:0.65; transform:scale(0.95); }} 50% {{ opacity:1; transform:scale(1.08); }} }}
    </style>
  </defs>
  <line x1="20" y1="{cy}" x2="{cx-34}" y2="{cy}" stroke="url(#nwDivL)" stroke-width="1"/>
  <line x1="{cx+34}" y1="{cy}" x2="{w-20}" y2="{cy}" stroke="url(#nwDivR)" stroke-width="1"/>
  <path d="M {cx-24} {cy} L {cx-12} {cy-4} L {cx-12} {cy+4} Z M {cx+24} {cy} L {cx+12} {cy-4} L {cx+12} {cy+4} Z" fill="{STEEL}" opacity="0.75"/>
  <polygon class="pulse" points="{cx},{cy-8} {cx+9},{cy} {cx},{cy+8} {cx-9},{cy}" fill="{MID}" stroke="{ICE}" stroke-width="1.4"/>
  <circle class="pulse" cx="{cx}" cy="{cy}" r="2.6" fill="{ICE}"/>
</svg>"""
    _write("assets/graphics/nw-divider.svg", svg)


# ---------------------------------------------------------------------------
# 2. Animated Terminal — THE WATCHTOWER // SECURE CHANNEL
# ---------------------------------------------------------------------------

def build_terminal() -> None:
    w, h = 900, 360
    lines = [
        ("prompt", "watchtower@castle-black:~$ ./init_nights_watch.sh --verify", 0.15, 44, MOON),
        ("sys",    "> Initializing Night's Watch...",                              0.60, 34, ICE),
        ("sys",    "> Establishing secure connection...",                          1.05, 38, ICE),
        ("sys",    "> Scanning the unknown...",                                    1.48, 30, SILVER),
        ("ok",     "> Intelligence systems online.",                               1.88, 32, GREEN),
        ("id",     "> Developer identified: AYUSH NAVALE",                         2.30, 40, MOON),
        ("ok",     "> Mission: BUILD. LEARN. PROTECT.",                            2.72, 36, ICE),
        ("oath",   "> The Wall must never fall.",                                  3.12, 30, RED_HI),
    ]
    # Pure clip-rect reveal animations (holds all 8 lines visible from 3.55s -> 10.1s!)
    clip_defs = []
    line_els = []
    y0 = 84
    step = 26
    for i, (kind, text, start, chars, col) in enumerate(lines):
        y = y0 + i * step
        cid = f"tc{i}"
        est_w = 810
        dur = max(0.36, chars * 0.011)
        clip_defs.append(f"""
      <clipPath id="{cid}">
        <rect x="34" y="{y-17}" width="0" height="24">
          <animate attributeName="width"
                   values="0;0;{est_w};{est_w};0"
                   keyTimes="0;{start/11.0:.4f};{(start+dur)/11.0:.4f};0.92;1"
                   dur="11s" repeatCount="indefinite"/>
        </rect>
      </clipPath>""")
        weight = "700" if kind in ("id", "oath", "prompt") else "400"
        line_els.append(
            f'<g clip-path="url(#{cid})">'
            f'<text x="36" y="{y}" font-family="\'Cascadia Mono\',Consolas,\'Courier New\',monospace" '
            f'font-size="14.5" font-weight="{weight}" fill="{col}" letter-spacing="0.4">{_esc(text)}</text>'
            f'</g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
  <title>The Watchtower — Secure Channel Terminal</title>
  <desc>Animated Night's Watch command terminal displaying system initialization and developer identification for Ayush Navale.</desc>
  <defs>
    <linearGradient id="termBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#09101C"/>
      <stop offset="100%" stop-color="{OBS}"/>
    </linearGradient>
    <linearGradient id="hdrBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0D192B"/>
      <stop offset="50%" stop-color="#08111E"/>
      <stop offset="100%" stop-color="#0D192B"/>
    </linearGradient>
    <linearGradient id="scanGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{ICE}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{ICE}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{ICE}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="crtLines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#FFFFFF" fill-opacity="0.025"/>
    </pattern>
    {''.join(clip_defs)}
    <style>
      .blink {{ animation: nwBlink 1.1s steps(2, start) infinite; }}
      .ledPulse {{ animation: nwLed 2.6s ease-in-out infinite; }}
      .scan {{ animation: nwScan 5.5s linear infinite; }}
      @keyframes nwBlink {{ 0%,49% {{ opacity:1; }} 50%,100% {{ opacity:0; }} }}
      @keyframes nwLed {{ 0%,100% {{ opacity:0.55; }} 50% {{ opacity:1; }} }}
      @keyframes nwScan {{ 0% {{ transform:translateY(-60px); }} 100% {{ transform:translateY({h+60}px); }} }}
    </style>
  </defs>

  <!-- Outer frame -->
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="4" fill="url(#termBg)" stroke="{STEEL}" stroke-opacity="0.45" stroke-width="1"/>
  <!-- Header bar -->
  <rect x="1" y="1" width="{w-2}" height="42" rx="4" fill="url(#hdrBg)"/>
  <line x1="1" y1="43" x2="{w-1}" y2="43" stroke="{ICE}" stroke-opacity="0.32" stroke-width="1"/>
  <!-- Header LEDs styled as forged studs -->
  <circle cx="24" cy="22" r="4.5" fill="{RED}"/>
  <circle cx="42" cy="22" r="4.5" fill="{AMBER}" opacity="0.85"/>
  <circle class="ledPulse" cx="60" cy="22" r="4.5" fill="{ICE}"/>
  <!-- Terminal Title -->
  <text x="{w/2}" y="27" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-size="13" font-weight="700" fill="{MOON}" letter-spacing="3.6">THE WATCHTOWER  //  SECURE CHANNEL</text>
  <!-- Right status -->
  <text x="{w-24}" y="26" text-anchor="end" font-family="Consolas,monospace" font-size="10.5" fill="{GREEN}" letter-spacing="1.4">● SIGNAL ENCRYPTED</text>

  <!-- Subtle grid / stone-etch texture -->
  <rect x="2" y="44" width="{w-4}" height="{h-46}" fill="url(#crtLines)"/>
  <!-- Left rune gutter -->
  <line x1="20" y1="60" x2="20" y2="{h-46}" stroke="{STEEL}" stroke-opacity="0.18" stroke-width="1"/>

  <!-- Typed command sequence -->
  {''.join(line_els)}

  <!-- Final blinking cursor -->
  <text x="36" y="{y0 + 8*step + 8}" font-family="Consolas,monospace" font-size="13" fill="{STEEL}" opacity="0.88">watchtower@castle-black:~$</text>
  <rect class="blink" x="260" y="{y0 + 8*step - 5}" width="9" height="16" fill="{ICE}"/>

  <!-- Footer bar -->
  <line x1="24" y1="{h-34}" x2="{w-24}" y2="{h-34}" stroke="{STEEL}" stroke-opacity="0.24" stroke-width="1"/>
  <text x="36" y="{h-14}" font-family="Consolas,monospace" font-size="10" fill="{STEEL}" letter-spacing="1.4">NODE: NORTH-WALL-01   |   CLEARANCE: SYMBIOTEX01   |   STATUS: ACTIVE WATCH</text>
  <text x="{w-36}" y="{h-14}" text-anchor="end" font-family="Consolas,monospace" font-size="10" fill="{ICE}" opacity="0.85" letter-spacing="1.2">LOOP 11.0s</text>

  <!-- Sweeping scanline beam -->
  <rect class="scan" x="2" y="0" width="{w-4}" height="46" fill="url(#scanGrad)" pointer-events="none"/>
  {_corner_brackets(w, h, pad=1, ln=16, color=ICE)}
</svg>"""
    _write("assets/terminal/watchtower-terminal.svg", svg)


# ---------------------------------------------------------------------------
# 3. Technology Arsenal — THE WATCHER'S ARSENAL (23 Technologies, 5 Houses)
# ---------------------------------------------------------------------------

def _tech_glyph(name: str, cx: float, cy: float) -> str:
    """Clean, recognizable, self-contained geometric emblem for each tech."""
    k = name.lower()
    # Accent colors chosen subtly to harmonize on obsidian steel
    if k == "python":
        return f'<rect x="{cx-10}" y="{cy-10}" width="11" height="11" rx="3" fill="#4B8BBE"/><rect x="{cx-1}" y="{cy-1}" width="11" height="11" rx="3" fill="#FFD43B"/><circle cx="{cx-6}" cy="{cy-6}" r="1.4" fill="{OBS}"/><circle cx="{cx+6}" cy="{cy+6}" r="1.4" fill="{OBS}"/>'
    if k == "c":
        return f'<polygon points="{cx},{cy-12} {cx+11},{cy-6} {cx+11},{cy+6} {cx},{cy+12} {cx-11},{cy+6} {cx-11},{cy-6}" fill="#5C85D6" fill-opacity="0.24" stroke="#78A2EE" stroke-width="1.5"/><text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="Consolas,monospace" font-weight="700" font-size="13" fill="{MOON}">C</text>'
    if k == "c++":
        return f'<polygon points="{cx},{cy-12} {cx+11},{cy-6} {cx+11},{cy+6} {cx},{cy+12} {cx-11},{cy+6} {cx-11},{cy-6}" fill="#4A73C4" fill-opacity="0.24" stroke="#659AD2" stroke-width="1.5"/><text x="{cx}" y="{cy+4.5}" text-anchor="middle" font-family="Consolas,monospace" font-weight="700" font-size="10" fill="{MOON}">C++</text>'
    if k == "javascript":
        return f'<rect x="{cx-10}" y="{cy-10}" width="20" height="20" rx="3" fill="#E8C943"/><text x="{cx+1}" y="{cy+6.5}" text-anchor="middle" font-family="Arial,sans-serif" font-weight="900" font-size="11.5" fill="#0B0E14">JS</text>'
    if k == "sql":
        return f'<ellipse cx="{cx}" cy="{cy-6.5}" rx="9" ry="3.4" fill="none" stroke="{ICE}" stroke-width="1.5"/><path d="M {cx-9} {cy-6.5} L {cx-9} {cy+6.5} A 9 3.4 0 0 0 {cx+9} {cy+6.5} L {cx+9} {cy-6.5}" fill="{ICE}" fill-opacity="0.16" stroke="{ICE}" stroke-width="1.5"/><path d="M {cx-9} {cy} A 9 3.4 0 0 0 {cx+9} {cy}" fill="none" stroke="{ICE}" stroke-width="1.2"/>'
    if k == "html5":
        return f'<polygon points="{cx-9},{cy-10} {cx+9},{cy-10} {cx+7},{cy+7} {cx},{cy+11} {cx-7},{cy+7}" fill="#E34F26" fill-opacity="0.88"/><text x="{cx}" y="{cy+4}" text-anchor="middle" font-family="Arial,sans-serif" font-weight="900" font-size="9.5" fill="#FFF">5</text>'
    if k == "css3":
        return f'<polygon points="{cx-9},{cy-10} {cx+9},{cy-10} {cx+7},{cy+7} {cx},{cy+11} {cx-7},{cy+7}" fill="#2965F1" fill-opacity="0.88"/><text x="{cx}" y="{cy+4}" text-anchor="middle" font-family="Arial,sans-serif" font-weight="900" font-size="9.5" fill="#FFF">3</text>'
    if k == "react":
        return f'<g fill="none" stroke="#61DAFB" stroke-width="1.25"><ellipse cx="{cx}" cy="{cy}" rx="11" ry="4.2"/><ellipse cx="{cx}" cy="{cy}" rx="11" ry="4.2" transform="rotate(60 {cx} {cy})"/><ellipse cx="{cx}" cy="{cy}" rx="11" ry="4.2" transform="rotate(120 {cx} {cy})"/></g><circle cx="{cx}" cy="{cy}" r="2.2" fill="#61DAFB"/>'
    if k == "vite":
        return f'<polygon points="{cx-10},{cy-8} {cx+10},{cy-8} {cx},{cy+11}" fill="#646CFF" fill-opacity="0.72" stroke="#9EA6FF" stroke-width="1"/><polygon points="{cx+2},{cy-10} {cx-3},{cy} {cx+1},{cy} {cx-1},{cy+9} {cx+6},{cy-2} {cx+1},{cy-2}" fill="#FFD43B"/>'
    if k == "tensorflow":
        return f'<polygon points="{cx},{cy-11} {cx+10},{cy-5} {cx+10},{cy-1} {cx+3},{cy-5} {cx+3},{cy+2} {cx+7},{cy} {cx+7},{cy+4} {cx+3},{cy+6} {cx+3},{cy+11} {cx-2},{cy+11} {cx-2},{cy-5} {cx-10},{cy-1} {cx-10},{cy-5}" fill="#FF8C2A"/>'
    if k == "numpy":
        return f'<polygon points="{cx},{cy-11} {cx+10},{cy-5.5} {cx+10},{cy+5.5} {cx},{cy+11} {cx-10},{cy+5.5} {cx-10},{cy-5.5}" fill="#4DABCF" fill-opacity="0.28" stroke="#4DABCF" stroke-width="1.3"/><text x="{cx}" y="{cy+4}" text-anchor="middle" font-family="Consolas,monospace" font-weight="700" font-size="10.5" fill="{MOON}">Np</text>'
    if k == "pandas":
        return f'<rect x="{cx-8}" y="{cy-9}" width="3.2" height="18" rx="1" fill="#8A76E6"/><rect x="{cx-2.5}" y="{cy-5}" width="3.2" height="10" rx="1" fill="#FFD43B"/><rect x="{cx+3}" y="{cy-11}" width="3.2" height="22" rx="1" fill="#E7EDF4"/>'
    if k == "matplotlib":
        return f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="{MID}" stroke="#6AA9D6" stroke-width="1.3"/><path d="M {cx} {cy} L {cx+8} {cy-5} A 9.5 9.5 0 0 0 {cx-2} {cy-9.3} Z" fill="#E89C4E" fill-opacity="0.88"/><path d="M {cx} {cy} L {cx-2} {cy-9.3} A 9.5 9.5 0 0 0 {cx-8} {cy+4} Z" fill="{ICE}" fill-opacity="0.8"/><path d="M {cx} {cy} L {cx-8} {cy+4} A 9.5 9.5 0 0 0 {cx+6} {cy+7} Z" fill="#9B2636" fill-opacity="0.88"/>'
    if k == "firebase":
        return f'<path d="M {cx-7} {cy+9} L {cx-5} {cy-9} L {cx} {cy-1} L {cx+5} {cy-6} L {cx+7} {cy+9} L {cx} {cy+12} Z" fill="#FFA611" fill-opacity="0.9"/><path d="M {cx-7} {cy+9} L {cx+5} {cy-6} L {cx+7} {cy+9} L {cx} {cy+12} Z" fill="#FFCA28" fill-opacity="0.82"/>'
    if k == "supabase":
        return f'<polygon points="{cx+1},{cy-11} {cx-9},{cy+1} {cx-0.5},{cy+1} {cx-1},{cy+11} {cx+9},{cy-1} {cx+0.5},{cy-1}" fill="#3ECF8E"/>'
    if k == "oracle sql":
        return f'<rect x="{cx-11}" y="{cy-6}" width="22" height="12" rx="6" fill="none" stroke="#EA3838" stroke-width="2.6"/><text x="{cx}" y="{cy+3}" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="6.2" fill="{MOON}">ORA</text>'
    if k == "fastapi":
        return f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="#009688"/><polygon points="{cx+2},{cy-7} {cx-4},{cy+1} {cx},{cy+1} {cx-2},{cy+7} {cx+4},{cy-1} {cx},{cy-1}" fill="#FFFFFF"/>'
    if k == "git":
        return f'<rect x="{cx-8}" y="{cy-8}" width="16" height="16" rx="2.5" transform="rotate(45 {cx} {cy})" fill="#F05032"/><circle cx="{cx}" cy="{cy-4}" r="1.8" fill="#FFF"/><circle cx="{cx}" cy="{cy+4}" r="1.8" fill="#FFF"/><circle cx="{cx+4}" cy="{cy}" r="1.8" fill="#FFF"/><path d="M {cx} {cy-4} L {cx} {cy+4} M {cx} {cy-3} L {cx+4} {cy}" stroke="#FFF" stroke-width="1.3"/>'
    if k == "github":
        return f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="{MOON}"/><path d="M {cx-4.5} {cy+10} L {cx-4.5} {cy+5.5} C {cx-8} {cy+6} {cx-8.5} {cy+2} {cx-8.5} {cy+2} C {cx-5.5} {cy+1.5} {cx-4.5} {cy+3.5} {cx-4.5} {cy+3.5} L {cx-4.5} {cy+1.5} C {cx-6.8} {cy+0.8} {cx-7.5} {cy-1.8} {cx-6} {cy-4} L {cx-6.5} {cy-7} L {cx-3.2} {cy-5.2} L {cx+3.2} {cy-5.2} L {cx+6.5} {cy-7} L {cx+6} {cy-4} C {cx+7.5} {cy-1.8} {cx+6.8} {cy+0.8} {cx+4.5} {cy+1.5} L {cx+4.5} {cy+10} Z" fill="{OBS}"/>'
    if k == "vs code":
        return f'<polygon points="{cx+5},{cy-10} {cx+10},{cy-7} {cx+10},{cy+7} {cx+5},{cy+10} {cx-7},{cy-2} {cx-10},{cy-4} {cx-7},{cy-6} {cx+5},{cy+4}" fill="#007ACC"/><polygon points="{cx+5},{cy-10} {cx-10},{cy+4} {cx-7},{cy+6} {cx+5},{cy-4}" fill="#29A3F0" fill-opacity="0.9"/>'
    if k == "power bi":
        return f'<rect x="{cx-8}" y="{cy+1}" width="4" height="9" rx="1" fill="#E6AD10"/><rect x="{cx-2}" y="{cy-4}" width="4" height="14" rx="1" fill="#F2C811"/><rect x="{cx+4}" y="{cy-10}" width="4" height="20" rx="1" fill="#FFE047"/>'
    if k == "tableau":
        return f'<g stroke-linecap="round"><line x1="{cx}" y1="{cy-9}" x2="{cx}" y2="{cy+9}" stroke="#E97627" stroke-width="2"/><line x1="{cx-9}" y1="{cy}" x2="{cx+9}" y2="{cy}" stroke="#E97627" stroke-width="2"/><line x1="{cx-6}" y1="{cy-8}" x2="{cx-6}" y2="{cy-3}" stroke="#4E79A7" stroke-width="1.6"/><line x1="{cx-8.5}" y1="{cy-5.5}" x2="{cx-3.5}" y2="{cy-5.5}" stroke="#4E79A7" stroke-width="1.6"/><line x1="{cx+6}" y1="{cy+3}" x2="{cx+6}" y2="{cy+8}" stroke="#59A14F" stroke-width="1.6"/><line x1="{cx+3.5}" y1="{cy+5.5}" x2="{cx+8.5}" y2="{cy+5.5}" stroke="#59A14F" stroke-width="1.6"/></g>'
    if k == "canva":
        return f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="#18A3B8"/><text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-weight="700" font-size="13" fill="#FFF">C</text>'
    return f'<circle cx="{cx}" cy="{cy}" r="8" fill="{ICE}" fill-opacity="0.3" stroke="{ICE}" stroke-width="1.4"/>'


def build_arsenal() -> None:
    categories = [
        ("I · PROGRAMMING", ["Python", "C", "C++", "JavaScript", "SQL"]),
        ("II · FRONTEND", ["HTML5", "CSS3", "React", "Vite"]),
        ("III · AI & DATA SCIENCE", ["TensorFlow", "NumPy", "Pandas", "Matplotlib"]),
        ("IV · BACKEND & DATABASE", ["Firebase", "Supabase", "Oracle SQL", "FastAPI"]),
        ("V · DEVELOPER TOOLS", ["Git", "GitHub", "VS Code", "Power BI", "Tableau", "Canva"]),
    ]
    w = 900
    row_h = 92
    pad_t = 24
    h = pad_t + len(categories) * row_h + 24

    rows_svg = []
    for r, (label, items) in enumerate(categories):
        y = pad_t + r * row_h
        rows_svg.append(
            f'<rect x="18" y="{y}" width="{w-36}" height="{row_h-12}" rx="4" '
            f'fill="{PANEL}" fill-opacity="0.82" stroke="{STEEL}" stroke-opacity="0.28" stroke-width="1"/>'
        )
        rows_svg.append(
            f'<line x1="18" y1="{y}" x2="18" y2="{y+row_h-12}" stroke="{ICE}" stroke-opacity="0.72" stroke-width="2.5"/>'
        )
        rows_svg.append(
            f'<text x="36" y="{y+45}" font-family="Georgia,serif" font-size="11.5" font-weight="700" '
            f'fill="{ICE}" letter-spacing="2.2">{_esc(label)}</text>'
        )
        # Evenly-spaced icon medallions across x=265..865
        slot_start = 258
        slot_w = (w - 34 - slot_start) / max(len(items), 6)
        # Center group nicely
        actual_span = len(items) * 98
        start_x = 278 if len(items) >= 5 else 278
        gap = (w - 40 - start_x) / len(items)
        gap = min(gap, 128)
        for idx, tech in enumerate(items):
            cx = start_x + idx * gap + 42
            cy = y + 32
            rows_svg.append(
                f'<g>'
                f'<rect x="{cx-36}" y="{cy-22}" width="72" height="60" rx="5" fill="#060A12" stroke="{STEEL}" stroke-opacity="0.30" stroke-width="1"/>'
                f'{_tech_glyph(tech, cx, cy-2)}'
                f'<text x="{cx}" y="{cy+29}" text-anchor="middle" font-family="Consolas,monospace" font-size="9.5" fill="{MOON}" opacity="0.92">{_esc(tech)}</text>'
                f'</g>'
            )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
  <title>The Watcher's Arsenal — Technology Stack</title>
  <desc>Organized grid of 23 technologies across Programming, Frontend, AI and Data Science, Backend and Database, and Developer Tools.</desc>
  <defs>
    <linearGradient id="arsBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#070C15"/>
      <stop offset="100%" stop-color="{OBS}"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="{w}" height="{h}" rx="4" fill="url(#arsBg)" stroke="{STEEL}" stroke-opacity="0.32" stroke-width="1"/>
  {''.join(rows_svg)}
  {_corner_brackets(w, h, pad=1, ln=16, color=ICE)}
</svg>"""
    _write("assets/technologies/watchers-arsenal.svg", svg)


# ---------------------------------------------------------------------------
# 4. Royal Archives — Verified Certifications & Achievements
# ---------------------------------------------------------------------------

def _wax_seal(cx: float, cy: float, r: float, color: str, monogram: str) -> str:
    # Scalloped royal wax seal polygon
    pts = []
    for i in range(24):
        ang = 2 * math.pi * i / 24.0
        rr = r * (1.0 if i % 2 == 0 else 0.89)
        pts.append(f"{cx + rr*math.cos(ang):.1f},{cy + rr*math.sin(ang):.1f}")
    return (
        f'<polygon points="{" ".join(pts)}" fill="{color}" stroke="#E5C07B" stroke-opacity="0.55" stroke-width="1"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r*0.70:.1f}" fill="none" stroke="{MOON}" stroke-opacity="0.45" stroke-width="0.9"/>'
        f'<text x="{cx}" y="{cy+4:.1f}" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="{r*0.46:.1f}" fill="{MOON}">{_esc(monogram)}</text>'
    )


def build_archives() -> None:
    cards = [
        ("2026", "JavaScript Essentials 1", "Cisco Networking Academy", "#1B5E86", "JS1"),
        ("2026", "JavaScript Essentials 2", "Cisco Networking Academy", "#1B5E86", "JS2"),
        ("2026", "Python Essentials 1 & 2", "Cisco Networking Academy", "#1F4F73", "PY"),
        ("2026", "Networking Basics", "Cisco Networking Academy", "#1F4F73", "NET"),
        ("2026", "AI Virtual Internship", "Cisco · AICTE (2026)", "#7A2030", "AI"),
        ("2026", "Claude 101 & AI Fluency", "Anthropic · 4 Credentials", "#8A4A2E", "ANT"),
        ("2026", "Bharatiya Antariksh Hack", "ISRO · Hack2skill", "#22466B", "ISRO"),
        ("2026", "Datathon 2026", "MIT Academy of Engineering", "#3A4E63", "MIT"),
        ("2025", "Math Challenge (IYMC)", "Qualification & Performance", "#6B4F22", "IYMC"),
    ]
    w = 900
    cols = 3
    cw = 276
    ch = 112
    gx = 18
    gy = 16
    x0 = (w - (cols * cw + (cols - 1) * gx)) / 2
    y0 = 24
    rows = math.ceil(len(cards) / cols)
    h = int(y0 + rows * ch + (rows - 1) * gy + 44)

    items_svg = []
    for i, (year, title, issuer, seal_col, mono) in enumerate(cards):
        col = i % cols
        row = i // cols
        x = x0 + col * (cw + gx)
        y = y0 + row * (ch + gy)
        items_svg.append(f"""
  <g>
    <rect x="{x:.1f}" y="{y:.1f}" width="{cw}" height="{ch}" rx="4" fill="{PANEL}" stroke="{STEEL}" stroke-opacity="0.34" stroke-width="1"/>
    <rect x="{x:.1f}" y="{y:.1f}" width="{cw}" height="3" fill="{seal_col}"/>
    {_wax_seal(x + 36, y + 58, 22, seal_col, mono)}
    <text x="{x+70}" y="{y+34}" font-family="Consolas,monospace" font-size="9.5" fill="{ICE}" letter-spacing="1.8">VERIFIED · {_esc(year)}</text>
    <text x="{x+70}" y="{y+58}" font-family="Georgia,serif" font-size="13.5" font-weight="700" fill="{MOON}">{_esc(title)}</text>
    <text x="{x+70}" y="{y+78}" font-family="Consolas,monospace" font-size="10" fill="{SILVER}">{_esc(issuer)}</text>
    <line x1="{x+70}" y1="{y+90}" x2="{x+cw-16}" y2="{y+90}" stroke="{STEEL}" stroke-opacity="0.22" stroke-width="1"/>
    <text x="{x+cw-16}" y="{y+102}" text-anchor="end" font-family="Georgia,serif" font-style="italic" font-size="9.5" fill="{STEEL}">Sealed in Archive</text>
  </g>""")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
  <title>The Archives of Knowledge — Verified Seals</title>
  <desc>Illuminated archive seal cards documenting verified certifications from Cisco Networking Academy, AICTE, Anthropic, ISRO, MITAOE, and IYMC.</desc>
  <rect x="0" y="0" width="{w}" height="{h}" rx="4" fill="{OBS}" stroke="{STEEL}" stroke-opacity="0.32" stroke-width="1"/>
  {''.join(items_svg)}
  <text x="{w/2}" y="{h-16}" text-anchor="middle" font-family="Consolas,monospace" font-size="10" fill="{SILVER}" letter-spacing="1.1">VERIFIED RECORDS CROSS-CHECKED AGAINST AYUSHVERSE CERTIFICATE PDF ARCHIVE  ·  NO SELF-AWARDED BADGES</text>
  {_corner_brackets(w, h, pad=1, ln=16, color=RED_HI)}
</svg>"""
    _write("assets/archives/royal-archives.svg", svg)


# ---------------------------------------------------------------------------
# 5. Records of the Watch — Live GitHub Telemetry Card
# ---------------------------------------------------------------------------

def _compute_streaks(calendar: list[dict]) -> tuple[int, int, int]:
    best = cur = 0
    for day in calendar:
        if day["count"] > 0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    i = len(calendar) - 1
    if i >= 0 and calendar[i]["count"] == 0:
        i -= 1
    live = 0
    while i >= 0 and calendar[i]["count"] > 0:
        live += 1
        i -= 1
    peak = max((d["count"] for d in calendar), default=0)
    return best, live, peak


def build_war_records() -> None:
    snap = json.loads((DATA_DIR / "telemetry.json").read_text(encoding="utf-8"))
    gql_path = DATA_DIR / "graphql_summary.json"
    gql = json.loads(gql_path.read_text(encoding="utf-8")) if gql_path.exists() else {}

    contribs = int(snap["contributions"])
    repos_n = int(snap["public_repos"])
    active = int(snap["active_days"])
    tracked = int(snap["tracked_days"])
    stars = int(sum(int(r.get("stars", 0)) for r in snap.get("repos", [])))
    commits = int(gql.get("commit_contributions", 0))
    prs = int(gql.get("pr_contributions", 0))
    best_streak, cur_streak, peak_day = _compute_streaks(snap["calendar"])
    since = snap["window"]["since"]
    until = snap["window"]["until"]

    langs = snap["languages"]
    total_bytes = max(1, sum(int(v) for v in langs.values()))
    top_langs = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)[:5]
    lang_colors = {
        "Python": "#55D6FF",
        "TypeScript": "#4E8FE0",
        "JavaScript": "#E8C943",
        "HTML": "#D16B54",
        "CSS": "#9478D6",
    }

    w, h = 900, 392
    stats = [
        ("BATTLES FOUGHT",     f"{contribs:,}",          "Total contributions"),
        ("KINGDOMS FOUNDED",   f"{repos_n}",             "Public repositories"),
        ("RECORDS INSCRIBED",  f"{commits}" if commits else f"{active}", "Commit contributions" if commits else "Active days"),
        ("HONOURS RECEIVED",   f"{stars}",               "GitHub stars earned"),
        ("LONGEST VIGIL",      f"{best_streak}d",        f"Peak day: {peak_day} · PRs: {prs}"),
        ("NIGHTS ON WATCH",    f"{active}/{tracked}",    f"Active days · Streak: {cur_streak}d"),
    ]
    cw, ch, gx, gy = 276, 86, 18, 14
    x0 = (w - (3 * cw + 2 * gx)) / 2
    y0 = 26
    cards_svg = []
    for i, (label, val, real_lbl) in enumerate(stats):
        c, r = i % 3, i // 3
        x, y = x0 + c * (cw + gx), y0 + r * (ch + gy)
        accent = RED_HI if i == 3 else ICE
        cards_svg.append(f"""
  <g>
    <rect x="{x:.1f}" y="{y:.1f}" width="{cw}" height="{ch}" rx="4" fill="{PANEL}" stroke="{STEEL}" stroke-opacity="0.32" stroke-width="1"/>
    <line x1="{x:.1f}" y1="{y:.1f}" x2="{x+46:.1f}" y2="{y:.1f}" stroke="{accent}" stroke-width="2.2"/>
    <text x="{x+18}" y="{y+24}" font-family="Georgia,serif" font-size="10.2" font-weight="700" fill="{accent}" letter-spacing="1.8">{_esc(label)}</text>
    <text x="{x+18}" y="{y+56}" font-family="Georgia,serif" font-size="28" font-weight="700" fill="{MOON}">{_esc(val)}</text>
    <text x="{x+18}" y="{y+75}" font-family="Consolas,monospace" font-size="9.5" fill="{SILVER}">{_esc(real_lbl)}</text>
  </g>""")

    # Language bar chart
    ly = y0 + 2 * ch + gy + 28
    bar_x = 36
    bar_w = w - 72
    seg_svg = []
    cur_x = bar_x
    for name, b in top_langs:
        frac = b / total_bytes
        sw = max(2.0, bar_w * frac)
        col = lang_colors.get(name, STEEL)
        seg_svg.append(f'<rect x="{cur_x:.1f}" y="{ly+24}" width="{sw:.1f}" height="14" fill="{col}"/>')
        cur_x += sw
    # Legend row
    leg_svg = []
    lx_step = bar_w / len(top_langs)
    for i, (name, b) in enumerate(top_langs):
        pct = 100.0 * b / total_bytes
        lx = bar_x + i * lx_step
        col = lang_colors.get(name, STEEL)
        leg_svg.append(
            f'<rect x="{lx:.1f}" y="{ly+54}" width="10" height="10" rx="2" fill="{col}"/>'
            f'<text x="{lx+16:.1f}" y="{ly+63}" font-family="Consolas,monospace" font-size="11.5" fill="{MOON}">{_esc(name)}</text>'
            f'<text x="{lx+16:.1f}" y="{ly+79}" font-family="Consolas,monospace" font-size="10" fill="{SILVER}">{pct:.1f}% · {b/1024:.0f} KB</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
  <title>Records of the Watch — Public GitHub Telemetry</title>
  <desc>Verified public GitHub statistics for SymbioteX01 from {since} to {until}: {contribs} contributions across {repos_n} public repositories.</desc>
  <rect x="0" y="0" width="{w}" height="{h}" rx="4" fill="{OBS}" stroke="{STEEL}" stroke-opacity="0.32" stroke-width="1"/>
  {''.join(cards_svg)}
  <rect x="18" y="{ly-10}" width="{w-36}" height="122" rx="4" fill="{PANEL}" stroke="{STEEL}" stroke-opacity="0.28" stroke-width="1"/>
  <text x="{bar_x}" y="{ly+12}" font-family="Georgia,serif" font-size="11" font-weight="700" fill="{ICE}" letter-spacing="2.2">TONGUES OF THE REALM  ·  PUBLIC LANGUAGE BYTES ({total_bytes/1_000_000:.2f} MB)</text>
  <rect x="{bar_x}" y="{ly+24}" width="{bar_w}" height="14" rx="2" fill="#0B1322"/>
  <clipPath id="langClip"><rect x="{bar_x}" y="{ly+24}" width="{bar_w}" height="14" rx="2"/></clipPath>
  <g clip-path="url(#langClip)">{''.join(seg_svg)}</g>
  {''.join(leg_svg)}
  <text x="{w/2}" y="{h-16}" text-anchor="middle" font-family="Consolas,monospace" font-size="9.8" fill="{SILVER}" letter-spacing="0.8">PUBLIC SNAPSHOT: {since} → {until}  ·  SOURCE: data/telemetry.json  ·  NO THIRD-PARTY STAT CARDS</text>
  {_corner_brackets(w, h, pad=1, ln=16, color=ICE)}
</svg>"""
    _write("assets/contributions/war-records.svg", svg)


# ---------------------------------------------------------------------------
# 6. 3D Isometric Frozen-Kingdom Contribution Landscape
# ---------------------------------------------------------------------------

def build_3d_landscape() -> None:
    """Render an authentic 3D isometric frozen northern kingdom directly from
    data/telemetry.json — BOTH the full 53-week frontier panorama AND a heroic
    zoomed glacial citadel of the active window, zero clipping, zero fake data.
    """
    snap = json.loads((DATA_DIR / "telemetry.json").read_text(encoding="utf-8"))
    cal = snap["calendar"]
    contribs = int(snap["contributions"])
    since = snap["window"]["since"]
    until = snap["window"]["until"]

    first_dt = dt.date.fromisoformat(cal[0]["date"])
    pad = (first_dt.weekday() + 1) % 7
    cells = [{"date": "", "count": 0, "level": 0}] * pad + cal
    weeks = [cells[i:i + 7] for i in range(0, len(cells), 7)]
    while len(weeks[-1]) < 7:
        weeks[-1].append({"date": "", "count": 0, "level": 0})
    n_weeks = len(weeks)
    max_cnt = max(1, max(d["count"] for d in cal))

    w, h = 920, 440

    def face_colors(level: int, count: int) -> tuple[str, str, str, str]:
        if count == 0:
            return ("#101A2C", "#0B1322", "#070C16", "#1D324D")
        if level == 1:
            return ("#245D82", "#163F5C", "#0F2B40", "#4289B5")
        if level == 2:
            return ("#3B8CB8", "#245E82", "#17425E", "#6BB8E0")
        if level == 3:
            return ("#657FD9", "#3B52A6", "#263675", "#99B3FF")
        return ("#7EE4FF", "#38A2CC", "#225B87", "#D6F8FF")

    def render_iso_grid(sub_weeks: list[list[dict]], ox: float, oy: float,
                        tx: float, ty: float, ax: float, ay: float,
                        z_max: float, z_min: float = 3.0) -> tuple[str, str]:
        """Oblique isometric projection where weeks run horizontally left→right
        (ax, ay) and weekdays recede back-to-front (tx, ty) — fits 100% centered!
        """
        def proj(wx: float, dy: float, z: float) -> tuple[float, float]:
            return ox + wx * ax - dy * tx, oy + wx * ay + dy * ty - z

        nw = len(sub_weeks)
        c0, c1 = proj(-0.35, -0.35, 0), proj(nw + 0.35, -0.35, 0)
        c2, c3 = proj(nw + 0.35, 7.35, 0), proj(-0.35, 7.35, 0)
        slab_pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in (c0, c1, c2, c3))
        out_polys = []
        # Painter's order: dy back->front (0..6), wx left->right
        for dy in range(7):
            for wx in range(nw):
                cell = sub_weeks[wx][dy]
                cnt = int(cell["count"])
                lvl = int(cell["level"])
                z = z_min if cnt == 0 else (10.0 + z_max * ((cnt / max_cnt) ** 0.58))
                top_c, left_c, right_c, rim_c = face_colors(lvl, cnt)
                g = 0.08
                p0 = proj(wx + g, dy + g, z)
                p1 = proj(wx + 1 - g, dy + g, z)
                p2 = proj(wx + 1 - g, dy + 1 - g, z)
                p3 = proj(wx + g, dy + 1 - g, z)
                b1 = proj(wx + 1 - g, dy + g, 0)
                b2 = proj(wx + 1 - g, dy + 1 - g, 0)
                b3 = proj(wx + g, dy + 1 - g, 0)
                cls = ' class="spire"' if lvl == 4 else ""
                if z > z_min + 1.0:
                    out_polys.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in (p3,p2,b2,b3))}" fill="{left_c}" stroke="#04070D" stroke-width="0.35"/>')
                    out_polys.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in (p2,p1,b1,b2))}" fill="{right_c}" stroke="#04070D" stroke-width="0.35"/>')
                out_polys.append(f'<polygon{cls} points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in (p0,p1,p2,p3))}" fill="{top_c}" stroke="{rim_c}" stroke-width="0.45"/>')
        return slab_pts, "".join(out_polys)

    # 1) Full 53-week northern frontier strip (centered cleanly along bottom with generous clearance)
    full_slab, full_polys = render_iso_grid(
        weeks, ox=84.0, oy=342.0, tx=7.0, ty=6.2, ax=14.6, ay=-1.5, z_max=76.0, z_min=2.5
    )

    # 2) Heroic magnified glacial citadel of the last 8 weeks (upper-right glass stage, zero overlap!)
    active_weeks = weeks[-8:]
    act_dates = [d["date"] for wk in active_weeks for d in wk if d["date"]]
    act_label = f"{act_dates[0][:7]} → {act_dates[-1][:7]}" if act_dates else "RECENT"
    zoom_slab, zoom_polys = render_iso_grid(
        active_weeks, ox=536.0, oy=142.0, tx=10.2, ty=9.2, ax=32.0, ay=-2.6, z_max=78.0, z_min=2.8
    )

    # Delicate CSS snow drift particles & northern stars
    rng = random.Random(42)
    snow_els = []
    for i in range(44):
        sx = rng.uniform(20, w - 20)
        sy = rng.uniform(10, h - 20)
        sr = rng.uniform(0.9, 2.0)
        dur = rng.uniform(6.0, 12.0)
        delay = -rng.uniform(0, dur)
        snow_els.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{MOON}" opacity="0.48">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0,0; 18,48; 32,96" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.6;0" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    stars = "".join(
        f'<circle cx="{rng.uniform(18, w-18):.1f}" cy="{rng.uniform(14, 155):.1f}" r="{rng.uniform(0.6, 1.4):.1f}" fill="{MOON}" opacity="{rng.uniform(0.22, 0.78):.2f}"/>'
        for _ in range(60)
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
  <title>The Lands Beyond the Wall — 3D Contribution Landscape</title>
  <desc>Three-dimensional isometric terrain representing {contribs} real public GitHub contributions by SymbioteX01 from {since} to {until}. Height equals daily activity.</desc>
  <defs>
    <linearGradient id="sky3d" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#050812"/>
      <stop offset="48%" stop-color="#0B1629"/>
      <stop offset="100%" stop-color="{OBS}"/>
    </linearGradient>
    <radialGradient id="aurora3d" cx="68%" cy="22%" r="54%">
      <stop offset="0%" stop-color="{ICE}" stop-opacity="0.24"/>
      <stop offset="48%" stop-color="#6A4FB5" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{OBS}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="moon3d" cx="44%" cy="19%" r="22%">
      <stop offset="0%" stop-color="{MOON}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{ICE}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="fog3d" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{OBS}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{OBS}" stop-opacity="0.88"/>
    </linearGradient>
    <style>
      .spire {{ animation: spireGlow 3.2s ease-in-out infinite; }}
      @keyframes spireGlow {{ 0%,100% {{ fill:#55D6FF; }} 50% {{ fill:#D6F8FF; }} }}
    </style>
  </defs>

  <rect width="{w}" height="{h}" rx="4" fill="url(#sky3d)" stroke="{STEEL}" stroke-opacity="0.32" stroke-width="1"/>
  <rect width="{w}" height="{h}" fill="url(#aurora3d)"/>
  <rect width="{w}" height="{h}" fill="url(#moon3d)"/>
  {stars}
  <!-- Distant pale northern moon -->
  <circle cx="404" cy="80" r="24" fill="#D5E8F7" fill-opacity="0.14"/>
  <circle cx="404" cy="80" r="14" fill="#EAF4FC" fill-opacity="0.82"/>
  <!-- Silhouette mountain horizon -->
  <path d="M 0 215 L 88 166 L 165 190 L 260 148 L 350 185 L 455 142 L 560 180 L 660 144 L 765 182 L 855 150 L {w} 195 L {w} {h} L 0 {h} Z" fill="#070D1A" opacity="0.72"/>

  <!-- Subtle glass frame for magnified active citadel inset -->
  <rect x="444" y="18" width="456" height="206" rx="4" fill="#060D1A" fill-opacity="0.54" stroke="{ICE}" stroke-opacity="0.34" stroke-width="1"/>
  <text x="462" y="38" font-family="Georgia,serif" font-size="9.5" font-weight="700" fill="{ICE}" letter-spacing="2.2">ACTIVE CITADEL DETAIL  ·  LAST 8 WEEKS</text>
  <text x="884" y="38" text-anchor="end" font-family="Consolas,monospace" font-size="9.5" fill="{SILVER}">{_esc(act_label)}</text>
  <polygon points="{zoom_slab}" fill="#081222" stroke="{ICE}" stroke-opacity="0.28" stroke-width="0.9"/>
  {zoom_polys}

  <!-- Full 53-week northern frontier ridge (exact real data, 100% unclipped) -->
  <polygon points="{full_slab}" fill="#070F1C" stroke="{ICE}" stroke-opacity="0.28" stroke-width="1"/>
  {full_polys}

  <!-- Dashed sightline tying the full ridge's active edge to the magnified citadel -->
  <line x1="808" y1="224" x2="778" y2="254" stroke="{ICE}" stroke-opacity="0.45" stroke-width="0.9" stroke-dasharray="3,4"/>

  <!-- Subtle falling snow -->
  {''.join(snow_els)}

  <!-- Lower mist fade for legibility -->
  <rect x="0" y="{h-68}" width="{w}" height="68" fill="url(#fog3d)"/>

  <!-- Top-left title inscription -->
  <text x="28" y="38" font-family="Georgia,serif" font-size="10.5" font-weight="700" fill="{ICE}" letter-spacing="3.0">3D TERRAIN  ·  REAL CONTRIBUTION DATA</text>
  <text x="28" y="66" font-family="Georgia,serif" font-size="23" font-weight="700" fill="{MOON}" letter-spacing="2.6">THE LANDS BEYOND</text>
  <text x="28" y="92" font-family="Georgia,serif" font-size="23" font-weight="700" fill="{MOON}" letter-spacing="2.6">THE WALL</text>
  <text x="28" y="116" font-family="Consolas,monospace" font-size="10.2" fill="{SILVER}">{n_weeks} weeks × 7 days · Peak: {max_cnt}/day</text>
  <text x="28" y="133" font-family="Consolas,monospace" font-size="10.2" fill="{SILVER}">Height scaled to daily contributions</text>

  <!-- Axis label for full ridge -->
  <text x="36" y="400" font-family="Consolas,monospace" font-size="9.5" fill="{SILVER}" letter-spacing="1.2">DEC 2025</text>
  <text x="862" y="400" text-anchor="end" font-family="Consolas,monospace" font-size="9.5" fill="{ICE}" letter-spacing="1.2">DEC 2026 ▲</text>

  <!-- Bottom legend + total -->
  <text x="28" y="{h-18}" font-family="Consolas,monospace" font-size="10.5" fill="{MOON}">{contribs:,} CONTRIBUTIONS  ·  {since} → {until}</text>
  <g transform="translate({w-212}, {h-28})">
    <text x="0" y="9" font-family="Consolas,monospace" font-size="9.5" fill="{SILVER}">LESS</text>
    <rect x="34" y="0" width="12" height="12" rx="1.5" fill="#101A2C" stroke="#28405D" stroke-width="0.6"/>
    <rect x="52" y="0" width="12" height="12" rx="1.5" fill="#245D82"/>
    <rect x="70" y="0" width="12" height="12" rx="1.5" fill="#3B8CB8"/>
    <rect x="88" y="0" width="12" height="12" rx="1.5" fill="#657FD9"/>
    <rect x="106" y="0" width="12" height="12" rx="1.5" fill="#7EE4FF"/>
    <text x="126" y="9" font-family="Consolas,monospace" font-size="9.5" fill="{SILVER}">MORE</text>
  </g>
  {_corner_brackets(w, h, pad=1, ln=16, color=ICE)}
</svg>"""
    _write("assets/contributions/lands-beyond-the-wall.svg", svg)


# ---------------------------------------------------------------------------
# 7. Theme-Aware Night's Watch Contribution Crawler (Re-skinned real snake SVG)
# ---------------------------------------------------------------------------

def build_watch_crawler() -> None:
    dark_src = ROOT / "assets/animations/snake-dark.svg"
    light_src = ROOT / "assets/animations/snake-light.svg"
    if dark_src.exists():
        s = dark_src.read_text(encoding="utf-8")
        # Swap old Symbiote crimson palette -> Night's Watch obsidian-to-ice-blue palette!
        s = (s.replace("--cs:#E50914", "--cs:#9B2636")
              .replace("--ce:#111114", "--ce:#0B1220")
              .replace("--c0:#111114", "--c0:#0B1220")
              .replace("--c1:#3A0005", "--c1:#12334D")
              .replace("--c2:#69070D", "--c2:#1F5B7D")
              .replace("--c3:#A80008", "--c3:#3898C6")
              .replace("--c4:#E50914", "--c4:#55D6FF"))
        _write("assets/animations/watch-crawler-dark.svg", s)
    if light_src.exists():
        s = light_src.read_text(encoding="utf-8")
        s = (s.replace("--cs:#8B0000", "--cs:#0D4E73")
              .replace("--c1:#FFD7D2", "--c1:#CAE8F7")
              .replace("--c2:#FF9E96", "--c2:#7EC5E8")
              .replace("--c3:#E5484D", "--c3:#2C88BA")
              .replace("--c4:#8B0000", "--c4:#0B4C70"))
        _write("assets/animations/watch-crawler-light.svg", s)


# ---------------------------------------------------------------------------
# 8. Medieval Wax-Seal Contact Buttons & Closing Crest
# ---------------------------------------------------------------------------

def build_seal_button(out_rel: str, title: str, subtitle: str, monogram: str,
                      seal_color: str, accent: str) -> None:
    w, h = 278, 76
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
  <title>{_esc(title)} — {_esc(subtitle)}</title>
  <desc>Medieval seal link button for {_esc(title)}.</desc>
  <defs>
    <linearGradient id="sealBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0C1524"/>
      <stop offset="100%" stop-color="{OBS}"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="4" fill="url(#sealBg)" stroke="{STEEL}" stroke-opacity="0.45" stroke-width="1"/>
  <rect x="1" y="1" width="4" height="{h-2}" fill="{accent}"/>
  {_wax_seal(42, 38, 22, seal_color, monogram)}
  <text x="78" y="33" font-family="Georgia,serif" font-size="13.5" font-weight="700" fill="{MOON}" letter-spacing="2.2">{_esc(title)}</text>
  <text x="78" y="53" font-family="Consolas,monospace" font-size="10.2" fill="{SILVER}">{_esc(subtitle)}</text>
  <text x="{w-18}" y="42" text-anchor="end" font-family="Georgia,serif" font-size="15" fill="{accent}">↗</text>
</svg>"""
    _write(out_rel, svg)


def build_closing_crest() -> None:
    w, h = 900, 118
    cx = w / 2
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
  <title>SymbioteX01 — Night's Watch Closing Crest</title>
  <desc>Minimal engraved crest combining the Night's Watch oath and SymbioteX01 developer identity.</desc>
  <rect width="{w}" height="{h}" fill="{OBS}"/>
  <line x1="120" y1="22" x2="{cx-26}" y2="22" stroke="{STEEL}" stroke-opacity="0.38" stroke-width="1"/>
  <line x1="{cx+26}" y1="22" x2="{w-120}" y2="22" stroke="{STEEL}" stroke-opacity="0.38" stroke-width="1"/>
  <polygon points="{cx},12 {cx+10},22 {cx},32 {cx-10},22" fill="{MID}" stroke="{ICE}" stroke-width="1.3"/>
  <circle cx="{cx}" cy="22" r="2.6" fill="{RED_HI}"/>
  <text x="{cx}" y="60" text-anchor="middle" font-family="Georgia,serif" font-size="22" font-weight="700" fill="{MOON}" letter-spacing="6.5">SYMBIOTEX01</text>
  <text x="{cx}" y="82" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-size="12.5" fill="{ICE}" letter-spacing="2.4">We Are Venom  ·  The Watcher Beyond the Wall</text>
  <text x="{cx}" y="102" text-anchor="middle" font-family="Consolas,monospace" font-size="9.5" fill="{STEEL}" letter-spacing="1.8">THE WALL STANDS.  THE WATCH CONTINUES.</text>
</svg>"""
    _write("assets/hero/closing-crest.svg", svg)


def main() -> None:
    import sys
    if "--telemetry-only" in sys.argv:
        build_war_records()
        build_3d_landscape()
        print("\nTELEMETRY SVGs REFRESHED!")
        return
    build_divider()
    build_terminal()
    build_arsenal()
    build_archives()
    build_war_records()
    build_3d_landscape()
    # Re-ensure crawler SVGs are themed correctly
    build_watch_crawler()
    build_seal_button("assets/hero/seal-github.svg", "GITHUB", "github.com/SymbioteX01", "GH", "#1B4E72", ICE)
    build_seal_button("assets/hero/seal-portfolio.svg", "AYUSHVERSE", "symbiotex01.github.io", "AV", "#7A2030", RED_HI)
    build_seal_button("assets/hero/seal-email.svg", "SEND A RAVEN", "ayushnavale210@gmail.com", "✉", "#354B60", SILVER)
    build_closing_crest()
    print("\nALL NIGHT'S WATCH SVGs GENERATED!")


if __name__ == "__main__":
    main()
