#!/usr/bin/env python3
"""Cinematic motion engine for SymbioteX01 — The Night's Watch.

Transforms original high-resolution dark-fantasy stills in ../assets_src/
into seamless-looping 24-bit animated WebP assets (and reduced-motion
still fallbacks) inside SymbioteX01/assets/.

Every effect uses integer-cycle periodic math so frame N-1 loops seamlessly
into frame 0 with zero jump cut.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
WORKSPACE = ROOT.parent
SRC_DIR = WORKSPACE / "assets_src"
FONTS_DIR = ROOT / "scripts" / "fonts"

CINZEL_REGULAR = str(FONTS_DIR / "Cinzel-Regular.ttf")
CINZEL_SEMI = str(FONTS_DIR / "Cinzel-SemiBold.ttf")
CINZEL_BOLD = str(FONTS_DIR / "Cinzel-Bold.ttf")
SERIF_ITALIC = str(FONTS_DIR / "InstrumentSerif-Italic.ttf")
MONO_FONT = r"C:\Windows\Fonts\consola.ttf"
if not os.path.exists(MONO_FONT):
    MONO_FONT = str(FONTS_DIR / "Archivo-variable.ttf")

# Night's Watch palette (RGB)
OBSIDIAN = (5, 6, 9)
MIDNIGHT = (8, 14, 25)
ICE_BLUE = (85, 214, 255)
MOONLIGHT = (231, 237, 244)
SILVER = (154, 167, 181)
STEEL = (131, 150, 168)
BLOOD_RED = (155, 38, 54)
TORCH_AMBER = (255, 165, 72)


# ---------------------------------------------------------------------------
# Image & geometry helpers
# ---------------------------------------------------------------------------

def load_cropped(filename: str, w: int, h: int, cx: float = 0.5, cy: float = 0.5,
                 crop_scale: float = 1.0) -> np.ndarray:
    """Load RGB float32 [0,1] image, aspect-fill cropped around (cx, cy)."""
    im = Image.open(SRC_DIR / filename).convert("RGB")
    sw, sh = im.size
    target_ar = w / h
    src_ar = sw / sh
    if src_ar > target_ar:
        ch = sh * crop_scale
        cw = ch * target_ar
    else:
        cw = sw * crop_scale
        ch = cw / target_ar
    cw = min(cw, sw)
    ch = min(ch, sh)
    x0 = max(0.0, min(sw - cw, cx * sw - cw / 2.0))
    y0 = max(0.0, min(sh - ch, cy * sh - ch / 2.0))
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    # Render slightly larger for safe zoom headroom
    im = im.resize((w, h), Image.Resampling.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0


def ken_burns(img: np.ndarray, phase: float, zoom_amp: float = 0.04,
              pan_x: float = 0.0, pan_y: float = 0.0) -> np.ndarray:
    """Smooth periodic zoom/pan (1.0 -> 1+zoom_amp -> 1.0)."""
    if zoom_amp == 0.0 and pan_x == 0.0 and pan_y == 0.0:
        return img
    h, w = img.shape[:2]
    ease = 0.5 - 0.5 * math.cos(2.0 * math.pi * phase)
    scale = 1.0 + zoom_amp * ease
    dx = pan_x * math.sin(2.0 * math.pi * phase)
    dy = pan_y * math.sin(2.0 * math.pi * phase)
    # Keep border inside image
    m = cv2.getRotationMatrix2D((w * 0.5, h * 0.5), 0.0, scale)
    m[0, 2] += dx
    m[1, 2] += dy
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REFLECT_101)


def vignette_and_grade(img: np.ndarray, bottom_dark: float = 0.55,
                       top_dark: float = 0.25, side_dark: float = 0.28,
                       cool_shadow: float = 0.08) -> np.ndarray:
    """Apply subtle cinematic obsidian edge shading and cool midnight shadows."""
    h, w = img.shape[:2]
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    x = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    top_mask = np.clip(1.0 - y / 0.34, 0.0, 1.0) ** 1.6 * top_dark
    bot_mask = np.clip((y - 0.52) / 0.48, 0.0, 1.0) ** 1.45 * bottom_dark
    side_mask = np.clip((np.abs(x) - 0.45) / 0.55, 0.0, 1.0) ** 1.8 * side_dark
    shade = np.clip(1.0 - np.maximum(np.maximum(top_mask, bot_mask), side_mask), 0.08, 1.0)
    out = img * shade[..., None]
    # Cool deep shadows slightly toward midnight blue #080E19
    luma = 0.299 * out[..., 0] + 0.587 * out[..., 1] + 0.114 * out[..., 2]
    shadow_w = np.clip(1.0 - luma * 2.2, 0.0, 1.0) * cool_shadow
    tint = np.array([8/255, 16/255, 32/255], dtype=np.float32)
    out = out * (1.0 - shadow_w[..., None]) + tint * shadow_w[..., None]
    return np.clip(out, 0.0, 1.0)


def detect_fire_sources(img: np.ndarray, min_area: int = 8,
                        max_sources: int = 18,
                        sat_min: int = 90, val_min: int = 175) -> list[tuple[float, float, float]]:
    """Detect real warm flame / candle / brazier pixel clusters via HSV mask.
    Returns list of (cx, cy, radius).
    """
    u8 = np.clip(img * 255.0, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV)
    # Warm amber/orange/gold hues (H in [5, 34])
    m1 = cv2.inRange(hsv, (4, sat_min, val_min), (36, 255, 255))
    # Hot white-yellow flame cores near warm pixels
    m2 = cv2.inRange(hsv, (0, 20, 235), (42, 255, 255))
    mask = cv2.bitwise_or(m1, cv2.bitwise_and(m2, cv2.dilate(m1, np.ones((7, 7), np.uint8))))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    num, _, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
    found = []
    for i in range(1, num):
        area = int(stats[i, cv2.CC_STAT_AREA])
        if area < min_area:
            continue
        cx, cy = float(centroids[i, 0]), float(centroids[i, 1])
        r = max(12.0, min(95.0, math.sqrt(area) * 2.2))
        found.append((area, cx, cy, r))
    found.sort(reverse=True)
    return [(cx, cy, r) for _, cx, cy, r in found[:max_sources]]


def make_radial_glow(h: int, w: int, cx: float, cy: float, radius: float) -> np.ndarray:
    yy, xx = np.ogrid[:h, :w]
    d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (radius * radius + 1e-6)
    return np.exp(-d2 * 1.45).astype(np.float32)


def precompute_tileable_noise(h: int, w: int, seed: int, octaves: int = 4,
                              freq_x: int = 4, freq_y: int = 2) -> np.ndarray:
    """Create horizontally-tileable smooth multi-octave FBM noise in [0, 1]."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    norm = 0.0
    for o in range(octaves):
        fx = freq_x * (2 ** o)
        fy = freq_y * (2 ** o)
        grid = rng.random((fy, fx), dtype=np.float32)
        # Tile horizontally before resize for seamless wrap
        padded = np.concatenate([grid[:, -2:], grid, grid[:, :2]], axis=1)
        resized = cv2.resize(padded, (int(w * (fx + 4) / fx), h),
                             interpolation=cv2.INTER_CUBIC)
        margin = int(w * 2 / fx)
        crop = resized[:, margin:margin + w]
        if crop.shape[1] != w:
            crop = cv2.resize(crop, (w, h), interpolation=cv2.INTER_LINEAR)
        acc += crop * amp
        norm += amp
        amp *= 0.52
    acc /= max(norm, 1e-6)
    acc = (acc - acc.min()) / max(1e-6, acc.max() - acc.min())
    return acc


def add_fog_band(img: np.ndarray, noise: np.ndarray, phase: float,
                 y_start: float, y_end: float, color_rgb: tuple[float, float, float],
                 strength: float = 0.18, speed: int = 1, vertical_fade: str = "band") -> np.ndarray:
    h, w = img.shape[:2]
    shift = int(round(phase * speed * w)) % w
    rolled = np.roll(noise, shift, axis=1)
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    if vertical_fade == "band":
        mid = 0.5 * (y_start + y_end)
        half = max(0.05, 0.5 * (y_end - y_start))
        vmask = np.clip(1.0 - np.abs(y - mid) / half, 0.0, 1.0) ** 1.4
    elif vertical_fade == "bottom":
        vmask = np.clip((y - y_start) / max(0.05, y_end - y_start), 0.0, 1.0) ** 1.3
    else:
        vmask = np.clip((y_end - y) / max(0.05, y_end - y_start), 0.0, 1.0) ** 1.3
    alpha = (np.clip((rolled - 0.25) / 0.75, 0.0, 1.0) * vmask * strength)[..., None]
    col = np.array(color_rgb, dtype=np.float32)
    return img * (1.0 - alpha) + col * alpha


# ---------------------------------------------------------------------------
# Snow, embers, dust motes, aurora
# ---------------------------------------------------------------------------

def make_snow_particles(count: int, w: int, h: int, seed: int,
                        wind_x: float = 0.85, streak: bool = False) -> list[dict]:
    rng = np.random.default_rng(seed)
    parts = []
    for _ in range(count):
        depth = float(rng.choice([0.35, 0.65, 1.0], p=[0.50, 0.34, 0.16]))
        # Use integer vertical/horizontal cycle speeds for seamless loop!
        vy_cycles = int(rng.choice([1, 2])) if depth < 0.7 else int(rng.choice([2, 3]))
        vx_cycles = int(round(vy_cycles * wind_x * rng.uniform(0.6, 1.3)))
        parts.append({
            "x0": float(rng.uniform(0, w)),
            "y0": float(rng.uniform(0, h)),
            "r": float(rng.uniform(0.9, 1.6) * (0.7 + depth * 1.4)),
            "alpha": float(rng.uniform(0.18, 0.68) * (0.55 + depth * 0.45)),
            "vy": vy_cycles,
            "vx": vx_cycles,
            "sway_a": float(rng.uniform(4.0, 14.0) * depth),
            "sway_p": float(rng.uniform(0, 2 * math.pi)),
            "streak": streak and depth > 0.6,
            "blur": depth > 0.85,
        })
    return parts


def draw_snow(canvas_rgba: Image.Image, parts: list[dict], phase: float,
              color: tuple[int, int, int] = (225, 238, 250)) -> Image.Image:
    w, h = canvas_rgba.size
    sharp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soft = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sharp)
    db = ImageDraw.Draw(soft)
    for p in parts:
        x = (p["x0"] + phase * p["vx"] * w + p["sway_a"] * math.sin(2 * math.pi * phase + p["sway_p"])) % w
        y = (p["y0"] + phase * p["vy"] * h) % h
        a = int(p["alpha"] * 255)
        r = p["r"]
        if p["streak"]:
            dx = 9.0 + r * 3.2
            dy = 3.2 + r * 0.9
            db.line([(x - dx, y - dy), (x, y)], fill=(*color, int(a * 0.65)), width=max(1, int(r * 0.9)))
        elif p["blur"]:
            db.ellipse([x - r, y - r, x + r, y + r], fill=(*color, a))
        else:
            ds.ellipse([x - r, y - r, x + r, y + r], fill=(*color, a))
    soft = soft.filter(ImageFilter.GaussianBlur(radius=1.15))
    out = Image.alpha_composite(canvas_rgba, soft)
    out = Image.alpha_composite(out, sharp)
    return out


def make_embers(sources: list[tuple[float, float, float]], per_source: int,
                seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    embers = []
    for cx, cy, r in sources:
        for _ in range(per_source):
            embers.append({
                "cx": cx + float(rng.uniform(-r * 0.35, r * 0.35)),
                "cy": cy,
                "rise": float(rng.uniform(45.0, 145.0)),
                "drift": float(rng.uniform(-22.0, 34.0)),
                "life_off": float(rng.uniform(0.0, 1.0)),
                "sway_p": float(rng.uniform(0.0, 2 * math.pi)),
                "size": float(rng.uniform(1.0, 2.5)),
                "col": (255, int(rng.integers(120, 200)), int(rng.integers(35, 95))),
            })
    return embers


def draw_embers(canvas_rgba: Image.Image, embers: list[dict], phase: float) -> Image.Image:
    w, h = canvas_rgba.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for e in embers:
        u = (phase + e["life_off"]) % 1.0
        alpha = math.sin(u * math.pi) ** 1.25
        if alpha < 0.05:
            continue
        x = e["cx"] + e["drift"] * u + 7.0 * math.sin(2 * math.pi * u * 2.0 + e["sway_p"])
        y = e["cy"] - e["rise"] * u
        r = e["size"] * (1.0 - 0.35 * u)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(*e["col"], int(alpha * 235)))
    layer = layer.filter(ImageFilter.GaussianBlur(radius=0.6))
    return Image.alpha_composite(canvas_rgba, layer)


def make_motes(count: int, w: int, h: int, seed: int,
               x_range: tuple[float, float] = (0.0, 1.0),
               y_range: tuple[float, float] = (0.0, 1.0)) -> list[dict]:
    rng = np.random.default_rng(seed)
    return [{
        "x": float(rng.uniform(x_range[0] * w, x_range[1] * w)),
        "y": float(rng.uniform(y_range[0] * h, y_range[1] * h)),
        "ax": float(rng.uniform(6.0, 18.0)),
        "ay": float(rng.uniform(6.0, 16.0)),
        "p": float(rng.uniform(0.0, 2 * math.pi)),
        "r": float(rng.uniform(0.9, 2.2)),
        "a": float(rng.uniform(0.25, 0.72)),
    } for _ in range(count)]


def draw_motes(canvas_rgba: Image.Image, motes: list[dict], phase: float,
               color: tuple[int, int, int] = (235, 220, 185)) -> Image.Image:
    w, h = canvas_rgba.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for m in motes:
        ang = 2 * math.pi * phase + m["p"]
        x = m["x"] + m["ax"] * math.sin(ang)
        y = m["y"] + m["ay"] * math.cos(ang)
        twinkle = 0.55 + 0.45 * math.sin(ang * 2.0 + m["p"])
        a = int(m["a"] * twinkle * 255)
        r = m["r"]
        d.ellipse([x - r, y - r, x + r, y + r], fill=(*color, a))
    layer = layer.filter(ImageFilter.GaussianBlur(radius=0.8))
    return Image.alpha_composite(canvas_rgba, layer)


# ---------------------------------------------------------------------------
# Articulated silhouettes: Flying Ravens & Soaring Dragon
# ---------------------------------------------------------------------------

def draw_raven(draw: ImageDraw.ImageDraw, x: float, y: float, scale: float,
               flap_phase: float, flip: bool = False, alpha: int = 235) -> None:
    """Draw a flapping jet-black raven silhouette."""
    s = scale
    dir_x = -1.0 if flip else 1.0
    flap = math.sin(flap_phase)
    # Body
    body_pts = [
        (x - 5.5 * s * dir_x, y + 0.5 * s),
        (x + 2.0 * s * dir_x, y - 1.3 * s),
        (x + 6.8 * s * dir_x, y - 0.6 * s),
        (x + 2.2 * s * dir_x, y + 1.6 * s),
        (x - 6.8 * s * dir_x, y + 2.2 * s),
    ]
    # Near wing (swept gull-wing arc with flap)
    tip_y = y - (11.5 * flap + 2.0) * s
    elbow_y = y - (5.5 * flap + 1.0) * s
    near_wing = [
        (x + 1.0 * s * dir_x, y - 0.5 * s),
        (x - 4.5 * s * dir_x, elbow_y),
        (x - 14.5 * s * dir_x, tip_y),
        (x - 8.5 * s * dir_x, elbow_y + 3.2 * s),
        (x - 2.0 * s * dir_x, y + 0.8 * s),
    ]
    # Far wing (offset slightly forward/up)
    far_tip_y = y - (9.5 * flap + 3.8) * s
    far_wing = [
        (x + 2.4 * s * dir_x, y - 0.8 * s),
        (x + 6.8 * s * dir_x, y - (4.8 * flap + 2.2) * s),
        (x + 13.8 * s * dir_x, far_tip_y),
        (x + 7.5 * s * dir_x, y - (2.0 * flap + 0.6) * s),
        (x + 1.2 * s * dir_x, y - 0.2 * s),
    ]
    col = (8, 10, 14, alpha)
    draw.polygon(far_wing, fill=col)
    draw.polygon(body_pts, fill=col)
    draw.polygon(near_wing, fill=col)


def draw_dragon(canvas_rgba: Image.Image, x: float, y: float, scale: float,
                flap_phase: float, pitch_deg: float = -8.0,
                alpha: int = 228) -> Image.Image:
    """Draw a sleek, anatomically cohesive winged dragon silhouette."""
    sw, sh = int(340 * scale), int(230 * scale)
    sw, sh = max(96, sw), max(72, sh)
    sprite = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(sprite)
    cx, cy = sw * 0.50, sh * 0.56
    u = scale * 2.0
    flap = math.sin(flap_phase)
    lag = math.sin(flap_phase - 0.55)
    col = (11, 14, 21, alpha)
    rim = (68, 92, 118, int(alpha * 0.55))

    # Smooth sweeping tail anchored deep inside the torso
    tail = [
        (cx - 4 * u, cy - 1.2 * u),
        (cx - 20 * u, cy + (1.5 + 1.8 * lag) * u),
        (cx - 38 * u, cy + (4.5 + 3.2 * lag) * u),
        (cx - 56 * u, cy + (7.5 + 4.2 * lag) * u),
        (cx - 40 * u, cy + (1.2 + 2.8 * lag) * u),
        (cx - 22 * u, cy - (0.5 - 1.5 * lag) * u),
        (cx - 4 * u, cy + 2.8 * u),
    ]
    # Body + muscular arched neck + horned head
    body = [
        (cx - 12 * u, cy + 0.2 * u),
        (cx - 4 * u, cy + 3.6 * u),
        (cx + 8 * u, cy + 3.4 * u),
        (cx + 16 * u, cy + 0.2 * u),
        (cx + 25 * u, cy - 3.6 * u),
        (cx + 33 * u, cy - 5.0 * u),
        (cx + 28 * u, cy - 7.0 * u),
        (cx + 31 * u, cy - 9.2 * u),
        (cx + 24 * u, cy - 7.2 * u),
        (cx + 16 * u, cy - 4.4 * u),
        (cx + 5 * u, cy - 3.4 * u),
        (cx - 10 * u, cy - 2.2 * u),
    ]
    # Broad swept near bat-wing firmly anchored to shoulder & flank (zero pinch!)
    sh_x, sh_y = cx + 9 * u, cy - 1.5 * u
    el_x, el_y = cx - 1 * u, cy - (15 * flap + 7) * u
    tip_x, tip_y = cx - 22 * u, cy - (26 * flap + 9) * u
    near_wing = [
        (sh_x, sh_y),
        (el_x, el_y),
        (tip_x, tip_y),
        (cx - 18 * u, cy - (14 * lag + 4) * u),
        (cx - 12 * u, cy - (17 * lag + 1) * u),
        (cx - 9 * u, cy - (7 * lag - 0.5) * u),
        (cx - 4 * u, cy - (9 * lag - 2.0) * u),
        (cx - 5 * u, cy + 2.4 * u),
        (cx + 7 * u, cy + 2.2 * u),
    ]
    # Far wing slightly higher & recessed behind neck
    fsh_x, fsh_y = cx + 10 * u, cy - 2.4 * u
    fel_x, fel_y = cx + 11 * u, cy - (13 * flap + 9) * u
    ftip_x, ftip_y = cx + 22 * u, cy - (22 * flap + 11) * u
    far_wing = [
        (fsh_x, fsh_y),
        (fel_x, fel_y),
        (ftip_x, ftip_y),
        (cx + 17 * u, cy - (12 * lag + 5) * u),
        (cx + 12 * u, cy - (6 * lag + 1) * u),
        (cx + 4 * u, cy - 1.6 * u),
    ]
    d.polygon(far_wing, fill=col)
    d.polygon(tail, fill=col)
    d.polygon(body, fill=col)
    d.polygon(near_wing, fill=col)
    d.line([(sh_x, sh_y), (el_x, el_y), (tip_x, tip_y)], fill=rim, width=max(1, int(scale * 1.1)))
    sprite = sprite.filter(ImageFilter.GaussianBlur(radius=0.55))
    sprite = sprite.rotate(pitch_deg, resample=Image.Resampling.BICUBIC, expand=True)
    canvas_rgba.alpha_composite(sprite, (int(x - sprite.width / 2), int(y - sprite.height / 2)))
    return canvas_rgba


# ---------------------------------------------------------------------------
# Crisp Engraved Cinzel Typography Overlays
# ---------------------------------------------------------------------------

def draw_tracked_text(draw: ImageDraw.ImageDraw, text: str, y: float, font: ImageFont.FreeTypeFont,
                      fill: tuple[int, int, int, int], tracking: float,
                      cx: float, shadow: bool = True, align: str = "center") -> float:
    """Render widely letter-spaced engraved text with soft obsidian drop shadow."""
    widths = [draw.textbbox((0, 0), ch, font=font)[2] - draw.textbbox((0, 0), ch, font=font)[0]
              for ch in text]
    # Better advance measurement using font.getlength
    advs = [font.getlength(ch) for ch in text]
    total_w = sum(advs) + tracking * max(0, len(text) - 1)
    if align == "center":
        x = cx - total_w / 2.0
    elif align == "left":
        x = cx
    else:
        x = cx - total_w
    for ch, adv in zip(text, advs):
        if shadow:
            draw.text((x + 1.5, y + 2.5), ch, font=font, fill=(0, 0, 0, int(fill[3] * 0.85)))
            draw.text((x, y + 1.0), ch, font=font, fill=(2, 6, 14, int(fill[3] * 0.72)))
        draw.text((x, y), ch, font=font, fill=fill)
        x += adv + tracking
    return total_w


def build_hero_overlay(w: int, h: int) -> tuple[Image.Image, Image.Image]:
    """Build (base_overlay, glow_layer) for the opening Hero title sequence."""
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    dg = ImageDraw.Draw(glow)

    f_eyebrow = ImageFont.truetype(CINZEL_SEMI, 13)
    f_title = ImageFont.truetype(CINZEL_BOLD, 56)
    f_name = ImageFont.truetype(CINZEL_SEMI, 22)
    f_role = ImageFont.truetype(CINZEL_REGULAR, 12)
    f_tag = ImageFont.truetype(SERIF_ITALIC, 22)

    cx = w / 2.0
    # Upper dark atmospheric band so white/silver title commands instantly
    top_grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dt = ImageDraw.Draw(top_grad)
    for y in range(h):
        yf = y / h
        a = 0
        if yf < 0.36:
            a = int(175 * ((1.0 - yf / 0.36) ** 1.4))
        elif yf > 0.62:
            a = int(225 * (((yf - 0.62) / 0.38) ** 1.35))
        if a > 0:
            dt.line([(0, y), (w, y)], fill=(4, 7, 13, a))
    ov = Image.alpha_composite(ov, top_grad)
    d = ImageDraw.Draw(ov)

    # Top eyebrow
    draw_tracked_text(d, "SYMBIOTEX01  ·  BEYOND THE WALL", 34, f_eyebrow,
                      (*ICE_BLUE, 215), tracking=5.2, cx=cx)

    # Main engraved title (nudged higher for crisp breathing room above bottom frame!)
    title_y = h - 196
    draw_tracked_text(dg, "THE NIGHT'S WATCH", title_y, f_title,
                      (*ICE_BLUE, 155), tracking=7.5, cx=cx, shadow=False)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=9.5))
    draw_tracked_text(d, "THE NIGHT'S WATCH", title_y, f_title,
                      (*MOONLIGHT, 250), tracking=7.5, cx=cx)

    # Metallic sword-divider with ice diamond center
    line_y = title_y + 70
    d.line([(cx - 280, line_y), (cx - 18, line_y)], fill=(*STEEL, 185), width=1)
    d.line([(cx + 18, line_y), (cx + 280, line_y)], fill=(*STEEL, 185), width=1)
    d.polygon([(cx, line_y - 6), (cx + 8, line_y), (cx, line_y + 6), (cx - 8, line_y)],
              fill=(*ICE_BLUE, 245))

    # Secondary heading + role + tagline (crisp high contrast!)
    draw_tracked_text(d, "AYUSH AMOL NAVALE", line_y + 14, f_name,
                      (*MOONLIGHT, 248), tracking=6.5, cx=cx)
    draw_tracked_text(d, "AI ENGINEER IN THE MAKING   |   BUILDER   |   EXPLORER",
                      line_y + 47, f_role, (206, 220, 235, 242), tracking=2.6, cx=cx)
    draw_tracked_text(d, "“Beyond the Wall, Intelligence Is the First Line of Defence.”",
                      line_y + 71, f_tag, (208, 234, 250, 244), tracking=0.4, cx=cx)

    # Subtle obsidian steel frame border (1px)
    d.rectangle([10, 10, w - 11, h - 11], outline=(*STEEL, 75), width=1)
    for (bx, by, sx, sy) in [(10, 10, 1, 1), (w - 11, 10, -1, 1),
                             (10, h - 11, 1, -1), (w - 11, h - 11, -1, -1)]:
        d.line([(bx, by), (bx + sx * 24, by)], fill=(*ICE_BLUE, 195), width=2)
        d.line([(bx, by), (bx, by + sy * 24)], fill=(*ICE_BLUE, 195), width=2)
    return ov, glow


def build_section_label(w: int, h: int, kicker: str, title: str,
                        subtitle: str = "", align: str = "left",
                        badge_right: str = "", accent: tuple[int, int, int] = ICE_BLUE) -> Image.Image:
    """Create refined obsidian lower-band cinematic location card overlay."""
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Bottom gradient scrim
    for y in range(int(h * 0.50), h):
        t = (y - h * 0.50) / (h * 0.50)
        a = int(222 * (t ** 1.45))
        d.line([(0, y), (w, y)], fill=(4, 6, 11, a))
    # Subtle top bar fade
    for y in range(0, 48):
        a = int(115 * ((1.0 - y / 48.0) ** 1.6))
        d.line([(0, y), (w, y)], fill=(4, 6, 11, a))

    f_kick = ImageFont.truetype(CINZEL_SEMI, 11)
    f_title = ImageFont.truetype(CINZEL_BOLD, 30 if align == "left" else 36)
    f_sub = ImageFont.truetype(SERIF_ITALIC, 18)
    f_badge = ImageFont.truetype(CINZEL_SEMI, 10)

    if align == "center":
        cx = w / 2.0
        draw_tracked_text(d, kicker, h - 108, f_kick, (*accent, 235), 4.0, cx)
        draw_tracked_text(d, title, h - 86, f_title, (*MOONLIGHT, 248), 5.0, cx)
        if subtitle:
            draw_tracked_text(d, subtitle, h - 42, f_sub, (206, 224, 240, 230), 0.3, cx)
    else:
        lx = 34
        y_base = h - (98 if subtitle else 78)
        d.line([(lx, y_base - 4), (lx + 26, y_base - 4)], fill=(*accent, 235), width=2)
        draw_tracked_text(d, kicker, y_base - 10, f_kick, (*accent, 230), 3.6, lx + 34, align="left")
        draw_tracked_text(d, title, y_base + 11, f_title, (*MOONLIGHT, 248), 3.8, lx, align="left")
        if subtitle:
            draw_tracked_text(d, subtitle, y_base + 50, f_sub, (202, 218, 234, 225), 0.25, lx, align="left")

    if badge_right:
        bw = sum(f_badge.getlength(c) for c in badge_right) + 2.4 * max(0, len(badge_right) - 1) + 26
        bx0, by0 = w - 26 - bw, 20
        d.rounded_rectangle([bx0, by0, w - 26, by0 + 26], radius=2,
                            fill=(6, 10, 18, 195), outline=(*accent, 145), width=1)
        draw_tracked_text(d, badge_right, by0 + 7, f_badge, (*MOONLIGHT, 235),
                          2.4, bx0 + bw / 2.0)

    # Frame + delicate corner steel brackets
    d.rectangle([0, 0, w - 1, h - 1], outline=(*STEEL, 72), width=1)
    for (bx, by, sx, sy) in [(0, 0, 1, 1), (w - 1, 0, -1, 1),
                             (0, h - 1, 1, -1), (w - 1, h - 1, -1, -1)]:
        d.line([(bx, by), (bx + sx * 18, by)], fill=(*accent, 195), width=2)
        d.line([(bx, by), (bx, by + sy * 18)], fill=(*accent, 195), width=2)
    return ov


def apply_fire_flicker(img: np.ndarray, glows: list[np.ndarray], phase: float,
                       idx_offset: float = 0.0, tint: tuple[float, float, float] = (1.0, 0.56, 0.18),
                       amp: float = 0.32, sequential: bool = False) -> np.ndarray:
    """Apply smooth periodic flickering fire/candle bloom at detected sources."""
    if not glows:
        return img
    h, w = img.shape[:2]
    acc = np.zeros((h, w), dtype=np.float32)
    for i, g in enumerate(glows):
        if sequential:
            # Traveling signal wave across watchtowers!
            wave = 0.5 + 0.5 * math.sin(2 * math.pi * (phase - i * 0.18))
            f = 0.10 + 1.15 * (wave ** 2.6)
        else:
            p = 2 * math.pi * phase + i * 1.9 + idx_offset
            f = (0.55
                 + 0.25 * math.sin(p * 2.0)
                 + 0.15 * math.sin(p * 3.0 + 0.7)
                 + 0.08 * math.cos(p * 5.0))
        acc += g * max(0.0, f)
    acc = np.clip(acc * amp, 0.0, 0.85)
    t_arr = np.array(tint, dtype=np.float32)
    # Screen-like additive warm glow
    return np.clip(img + acc[..., None] * t_arr * (1.0 - img * 0.45), 0.0, 1.0)


def apply_aurora(img: np.ndarray, noise_a: np.ndarray, noise_b: np.ndarray,
                 phase: float, y_limit: float = 0.56, strength: float = 0.32) -> np.ndarray:
    """Add flowing shimmering ice-blue & cyan northern aurora ribbons."""
    h, w = img.shape[:2]
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    shift1 = int(round(phase * w)) % w
    shift2 = int(round(-phase * w)) % w
    n1 = np.roll(noise_a, shift1, axis=1)
    n2 = np.roll(noise_b, shift2, axis=1)
    curtain_y = 0.26 + 0.11 * np.sin(2 * math.pi * (xx * 2.0 + phase))
    band = np.exp(-((yy - curtain_y) / 0.13) ** 2)
    sky_mask = np.clip(1.0 - xx / 0.78, 0.0, 1.0) * np.clip((y_limit - yy) / 0.25, 0.0, 1.0)
    rays = np.clip((n1 * 0.65 + n2 * 0.35 - 0.34) / 0.66, 0.0, 1.0) ** 1.3
    glow = (band * sky_mask * rays * strength)
    c1 = np.array([0.28, 0.86, 1.0], dtype=np.float32)
    c2 = np.array([0.36, 0.98, 0.82], dtype=np.float32)
    mix = 0.5 + 0.5 * np.sin(2 * math.pi * (xx * 1.5 - phase))
    col = c1 * mix[..., None] + c2 * (1.0 - mix[..., None])
    return np.clip(img + glow[..., None] * col * (1.0 - img * 0.35), 0.0, 1.0)


def apply_moon_beams(img: np.ndarray, phase: float, x_centers: list[float],
                     slope: float = 0.45, strength: float = 0.085,
                     color: tuple[float, float, float] = (0.55, 0.82, 1.0)) -> np.ndarray:
    h, w = img.shape[:2]
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    acc = np.zeros((h, w), dtype=np.float32)
    for i, xc in enumerate(x_centers):
        pulse = 0.65 + 0.35 * math.sin(2 * math.pi * phase + i * 1.7)
        d = xx - (xc + yy * slope)
        beam = np.exp(-(d / 0.09) ** 2) * (1.0 - yy * 0.55)
        acc += beam * pulse
    col = np.array(color, dtype=np.float32)
    return np.clip(img + (acc * strength)[..., None] * col, 0.0, 1.0)


def save_animated_webp(frames: list[Image.Image], out_path: Path, fps: float,
                       quality: int = 72, save_still: Path | None = None,
                       still_index: int = 0) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    duration_ms = int(round(1000.0 / fps))
    frames[0].save(
        out_path,
        format="WEBP",
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        quality=quality,
        method=4,
    )
    if save_still is not None:
        save_still.parent.mkdir(parents=True, exist_ok=True)
        frames[still_index].save(save_still, format="WEBP", quality=82, method=4)
    return out_path.stat().st_size


# ---------------------------------------------------------------------------
# Scene Builders (14 Bespoke Cinematic Westeros Loops)
# ---------------------------------------------------------------------------

def build_hero():
    w, h, n_frames, fps = 960, 500, 42, 12.0
    base = load_cropped("hero_wall.jpg", w, h, cx=0.50, cy=0.50, crop_scale=1.0)
    base = vignette_and_grade(base, bottom_dark=0.72, top_dark=0.38, side_dark=0.22, cool_shadow=0.14)
    # Explicit verified Castle Black parapet torches so they genuinely flicker!
    fires = [
        (0.472 * w, 0.803 * h, 18.0),
        (0.365 * w, 0.696 * h, 18.0),
        (0.499 * w, 0.717 * h, 15.0),
        (0.456 * w, 0.710 * h, 14.0),
        (0.553 * w, 0.728 * h, 14.0),
        (0.314 * w, 0.714 * h, 14.0),
    ]
    fire_glows = [make_radial_glow(h, w, cx, cy, r * 1.45) for cx, cy, r in fires]
    cloud_noise = precompute_tileable_noise(h, w, seed=101, octaves=4, freq_x=4, freq_y=2)
    mist_noise = precompute_tileable_noise(h, w, seed=102, octaves=3, freq_x=5, freq_y=2)
    snow = make_snow_particles(135, w, h, seed=11, wind_x=0.65, streak=False)
    ov, glow = build_hero_overlay(w, h)
    # Faint obsidian sheen gradient mask for sweeping light over title
    frames = []
    for k in range(n_frames):
        ph = k / n_frames
        fr = ken_burns(base, ph, zoom_amp=0.052, pan_x=5.0, pan_y=-3.0)
        fr = add_fog_band(fr, cloud_noise, ph, 0.0, 0.42, (0.20, 0.28, 0.38), strength=0.16, speed=1, vertical_fade="top")
        fr = add_fog_band(fr, mist_noise, ph, 0.56, 0.90, (0.36, 0.54, 0.72), strength=0.14, speed=1, vertical_fade="band")
        # Gentle ice-blue aurora pulse in upper sky right
        fr = apply_fire_flicker(fr, fire_glows, ph, tint=(1.0, 0.58, 0.20), amp=0.45)
        rgba = Image.fromarray(np.clip(fr * 255.0, 0, 255).astype(np.uint8)).convert("RGBA")
        # 6 flapping ravens gliding across the stormy northern sky
        rd = ImageDraw.Draw(rgba)
        raven_specs = [
            (0.05, 0.22, 1.10, 4, False, 0.0, 1.0),
            (0.28, 0.16, 0.85, 5, False, 1.1, 1.0),
            (0.54, 0.28, 0.68, 4, False, 2.3, 1.0),
            (0.76, 0.19, 0.92, 5, True, 0.8, 1.0),
            (0.18, 0.31, 0.55, 6, False, 3.1, 1.0),
            (0.65, 0.13, 0.72, 4, True, 4.4, 1.0),
        ]
        for x0, y0, sc, wf, flip, wp, spd in raven_specs:
            dir_s = -1.0 if flip else 1.0
            rx = ((x0 + dir_s * ph * spd) % 1.16 - 0.08) * w
            ry = y0 * h + math.sin(2 * math.pi * (ph + wp / 6.0)) * 12.0
            draw_raven(rd, rx, ry, sc, 2 * math.pi * wf * ph + wp, flip=flip, alpha=215)
        rgba = draw_snow(rgba, snow, ph)
        # Breathing title ice-blue halo
        ga = 0.62 + 0.38 * math.sin(2 * math.pi * ph)
        g_frame = glow.copy()
        a_ch = g_frame.split()[3].point(lambda v: int(v * ga))
        g_frame.putalpha(a_ch)
        rgba = Image.alpha_composite(rgba, g_frame)
        rgba = Image.alpha_composite(rgba, ov)
        frames.append(rgba.convert("RGB"))
    sz = save_animated_webp(frames, ROOT / "assets/hero/hero-beyond-the-wall.webp", fps=fps,
                            quality=74, save_still=ROOT / "assets/hero/hero-still.webp", still_index=0)
    print(f"hero-beyond-the-wall.webp: {sz/1024:.0f} KB ({len(fires)} fires)")


def build_oath_throne():
    w, h, n_frames, fps = 900, 350, 32, 10.0
    base = load_cropped("iron_throne_hall.jpg", w, h, cx=0.50, cy=0.54, crop_scale=1.0)
    base = vignette_and_grade(base, bottom_dark=0.68, top_dark=0.35, side_dark=0.32, cool_shadow=0.14)
    fires = detect_fire_sources(base, min_area=10, max_sources=8, val_min=180)
    glows = [make_radial_glow(h, w, cx, cy, r * 1.4) for cx, cy, r in fires]
    mist = precompute_tileable_noise(h, w, seed=201, octaves=3, freq_x=4, freq_y=2)
    embers = make_embers(fires[:4], 6, seed=202)
    motes = make_motes(40, w, h, seed=203, x_range=(0.15, 0.85), y_range=(0.08, 0.72))
    ov = build_section_label(w, h, "SYMBIOTEX01  ·  WE ARE VENOM", "THE OATH OF THE WATCHER",
                             "“The world is full of unknowns. I build the intelligence to face them.”",
                             align="center")
    frames = []
    for k in range(n_frames):
        ph = k / n_frames
        fr = ken_burns(base, ph, zoom_amp=0.032)
        fr = apply_moon_beams(fr, ph, [0.16, 0.62], slope=0.36, strength=0.09)
        fr = add_fog_band(fr, mist, ph, 0.50, 0.88, (0.30, 0.45, 0.64), strength=0.13)
        fr = apply_fire_flicker(fr, glows, ph, amp=0.36)
        rgba = Image.fromarray(np.clip(fr * 255, 0, 255).astype(np.uint8)).convert("RGBA")
        rgba = draw_motes(rgba, motes, ph, color=(190, 224, 255))
        rgba = draw_embers(rgba, embers, ph)
        rgba = Image.alpha_composite(rgba, ov)
        frames.append(rgba.convert("RGB"))
    sz = save_animated_webp(frames, ROOT / "assets/hero/oath-throne.webp", fps=fps, quality=72)
    print(f"oath-throne.webp: {sz/1024:.0f} KB ({len(fires)} fires)")


def build_generic_scene(filename: str, out_rel: str, w: int, h: int, n_frames: int, fps: float,
                        kicker: str, title: str, subtitle: str = "", badge: str = "",
                        cy: float = 0.5, cx: float = 0.5, crop_scale: float = 1.0,
                        seed: int = 1, snow_count: int = 0, snow_wind: float = 0.6,
                        snow_streak: bool = False, embers_per: int = 0, motes_n: int = 0,
                        motes_color: tuple[int, int, int] = (235, 220, 185),
                        fog: tuple[float, float, float, float] | None = None,
                        aurora: bool = False, beams: list[float] | None = None,
                        ravens: int = 0, dragon: bool = False,
                        sequential_fires: bool = False, fire_amp: float = 0.36,
                        fire_val_min: int = 180, ice_veins: bool = False,
                        map_beacons: bool = False, lightning: bool = False,
                        cool_tint: tuple[float, float, float] | None = None,
                        accent: tuple[int, int, int] = ICE_BLUE,
                        quality: int = 72) -> None:
    base = load_cropped(filename, w, h, cx=cx, cy=cy, crop_scale=crop_scale)
    if cool_tint is not None:
        base = np.clip(base * np.array(cool_tint, dtype=np.float32), 0.0, 1.0)
    base = vignette_and_grade(base, bottom_dark=0.58, top_dark=0.22, side_dark=0.24, cool_shadow=0.12)
    fires = detect_fire_sources(base, min_area=6, max_sources=14, val_min=fire_val_min)
    if sequential_fires and len(fires) < 3:
        # Verified watchtower beacon fire coordinates in proj_netpulse.jpg
        fires = [(0.346 * w, 0.279 * h, 14.0), (0.414 * w, 0.408 * h, 13.0), (0.505 * w, 0.445 * h, 12.0), (0.652 * w, 0.487 * h, 16.0)]
    glows = [make_radial_glow(h, w, fx, fy, r * 1.45) for fx, fy, r in fires]
    mist = precompute_tileable_noise(h, w, seed=seed + 10, octaves=3, freq_x=4, freq_y=2) if fog else None
    a1 = precompute_tileable_noise(h, w, seed=seed + 20, octaves=4, freq_x=3, freq_y=2) if aurora else None
    a2 = precompute_tileable_noise(h, w, seed=seed + 21, octaves=4, freq_x=5, freq_y=2) if aurora else None
    snow = make_snow_particles(snow_count, w, h, seed=seed + 30, wind_x=snow_wind, streak=snow_streak) if snow_count else []
    embers = make_embers(fires[:6], embers_per, seed=seed + 40) if embers_per else []
    motes = make_motes(motes_n, w, h, seed=seed + 50, x_range=(0.08, 0.92), y_range=(0.08, 0.78)) if motes_n else []

    # Optional subtle ice-blue fissure glow mask for CyberSentinel Wall
    vein_mask = None
    if ice_veins:
        gray = 0.299 * base[..., 0] + 0.587 * base[..., 1] + 0.114 * base[..., 2]
        edges = cv2.Canny((gray * 255).astype(np.uint8), 75, 160).astype(np.float32) / 255.0
        # Restrict to sheer icy cliff mid-left band
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
        roi = np.clip((0.78 - xx) / 0.28, 0, 1) * np.clip((yy - 0.28) / 0.16, 0, 1) * np.clip((0.86 - yy) / 0.22, 0, 1)
        blue_dom = np.clip((base[..., 2] - base[..., 0]) * 3.8, 0, 1)
        vein_mask = cv2.GaussianBlur(edges * roi * blue_dom, (7, 7), 0)

    # Optional map beacon points on carved stone relief map
    beacon_glows = []
    if map_beacons:
        pts = [(0.38, 0.56), (0.49, 0.45), (0.58, 0.52), (0.44, 0.68), (0.64, 0.61), (0.52, 0.59)]
        beacon_glows = [make_radial_glow(h, w, px * w, py * h, 18.0) for px, py in pts]

    ov = build_section_label(w, h, kicker, title, subtitle, align="left", badge_right=badge, accent=accent)

    frames = []
    for k in range(n_frames):
        ph = k / n_frames
        fr = ken_burns(base, ph, zoom_amp=0.032, pan_x=3.5 if dragon else 2.0)
        if aurora and a1 is not None and a2 is not None:
            fr = apply_aurora(fr, a1, a2, ph, y_limit=0.56, strength=0.34)
        if beams:
            fr = apply_moon_beams(fr, ph, beams, slope=0.38, strength=0.09)
        if fog and mist is not None:
            ys, ye, st = fog[0], fog[1], fog[2]
            col = (0.34, 0.48, 0.64) if len(fog) < 4 else (0.38, 0.52, 0.68)
            fr = add_fog_band(fr, mist, ph, ys, ye, col, strength=st, speed=1, vertical_fade="band")
        if vein_mask is not None:
            pulse = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(2 * math.pi * ph))
            fr = np.clip(fr + (vein_mask * pulse * 0.55)[..., None] * np.array([0.28, 0.85, 1.0], dtype=np.float32), 0, 1)
        if beacon_glows:
            fr = apply_fire_flicker(fr, beacon_glows, ph, tint=(0.33, 0.84, 1.0), amp=0.55, sequential=True)
        # Occasional distant atmospheric cloud sheet-lightning pulse
        if lightning and 0.62 <= ph <= 0.72:
            lp = math.sin((ph - 0.62) / 0.10 * math.pi) ** 3
            sky_w = np.clip((0.52 - np.linspace(0, 1, h, dtype=np.float32)[:, None]) / 0.35, 0, 1)
            left_w = np.clip((0.55 - np.linspace(0, 1, w, dtype=np.float32)[None, :]) / 0.35, 0, 1)
            fr = np.clip(fr + (sky_w * left_w * lp * 0.26)[..., None] * np.array([0.75, 0.88, 1.0], dtype=np.float32), 0, 1)
        fr = apply_fire_flicker(fr, glows, ph, amp=fire_amp, sequential=sequential_fires)
        rgba = Image.fromarray(np.clip(fr * 255, 0, 255).astype(np.uint8)).convert("RGBA")

        if ravens > 0:
            rd = ImageDraw.Draw(rgba)
            for ri in range(ravens):
                flip = (ri % 2 == 1)
                dir_s = -1.0 if flip else 1.0
                rx = ((0.18 * ri + 0.08 + dir_s * ph * 1.0) % 1.18 - 0.09) * w
                ry = (0.18 + 0.11 * (ri % 3)) * h + math.sin(2 * math.pi * ph + ri * 1.7) * 14.0
                draw_raven(rd, rx, ry, 0.72 + 0.18 * (ri % 2), 2 * math.pi * 4 * ph + ri * 1.4, flip=flip, alpha=210)

        if dragon:
            # Grand foreground-mid dragon sweeping across the open stormy sky on the left!
            dx = (0.04 + ph * 0.56) * w
            if ph > 0.78:
                # fade smoothly as it clears behind cloud/spire for seamless loop
                d_alpha = int(225 * max(0.0, (1.0 - ph) / 0.22))
            elif ph < 0.16:
                d_alpha = int(225 * (ph / 0.16))
            else:
                d_alpha = 225
            dy = (0.28 - 0.09 * ph) * h + math.sin(2 * math.pi * ph * 2.0) * 6.0
            if d_alpha > 10:
                rgba = draw_dragon(rgba, dx, dy, scale=0.68, flap_phase=2 * math.pi * 3 * ph,
                                   pitch_deg=-10.0, alpha=d_alpha)
            # Second distant tiny dragon banking higher in storm mist
            dx2 = (0.48 - ph * 0.34) * w
            dy2 = (0.14 + 0.03 * math.sin(2 * math.pi * ph)) * h
            d2_a = int(135 * math.sin(ph * math.pi))
            if d2_a > 10:
                rgba = draw_dragon(rgba, dx2, dy2, scale=0.34, flap_phase=2 * math.pi * 4 * ph + 1.2,
                                   pitch_deg=12.0, alpha=d2_a)

        if motes:
            rgba = draw_motes(rgba, motes, ph, color=motes_color)
        if embers:
            rgba = draw_embers(rgba, embers, ph)
        if snow:
            rgba = draw_snow(rgba, snow, ph)

        rgba = Image.alpha_composite(rgba, ov)
        frames.append(rgba.convert("RGB"))

    out = ROOT / out_rel
    sz = save_animated_webp(frames, out, fps=fps, quality=quality)
    print(f"{out_rel}: {sz/1024:.0f} KB ({len(fires)} fires)")


def build_closing_gates():
    w, h, n_frames, fps = 960, 440, 38, 11.0
    base = load_cropped("closing_gates.jpg", w, h, cx=0.50, cy=0.52, crop_scale=1.0)
    base = vignette_and_grade(base, bottom_dark=0.62, top_dark=0.42, side_dark=0.25, cool_shadow=0.14)
    fires = detect_fire_sources(base, min_area=12, max_sources=8, val_min=175)
    glows = [make_radial_glow(h, w, fx, fy, r * 1.65) for fx, fy, r in fires]
    mist = precompute_tileable_noise(h, w, seed=901, octaves=3, freq_x=4, freq_y=2)
    snow = make_snow_particles(110, w, h, seed=902, wind_x=0.35, streak=False)
    embers = make_embers(fires[:4], 9, seed=903)

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(h):
        yf = y / h
        a = int(180 * ((1 - yf / 0.30) ** 1.45)) if yf < 0.30 else (int(238 * (((yf - 0.62) / 0.38) ** 1.25)) if yf > 0.62 else 0)
        if a > 0:
            d.line([(0, y), (w, y)], fill=(4, 6, 11, a))
    f_kick = ImageFont.truetype(CINZEL_SEMI, 12)
    f_big = ImageFont.truetype(CINZEL_BOLD, 34)
    f_oath = ImageFont.truetype(CINZEL_SEMI, 16)
    f_sub = ImageFont.truetype(SERIF_ITALIC, 19)
    cx = w / 2.0
    draw_tracked_text(d, "CASTLE BLACK  ·  NORTHERN GATE", 26, f_kick, (*ICE_BLUE, 225), 5.0, cx)
    draw_tracked_text(d, "THE GATE REMAINS OPEN", 48, f_big, (*MOONLIGHT, 246), 6.0, cx)
    draw_tracked_text(d, "THE NIGHT IS DARK AND FULL OF POSSIBILITIES.", h - 82, f_oath,
                      (*MOONLIGHT, 245), 3.6, cx)
    d.line([(cx - 190, h - 52), (cx + 190, h - 52)], fill=(*ICE_BLUE, 155), width=1)
    draw_tracked_text(d, "The Watch Continues.  ·  SymbioteX01", h - 42, f_sub,
                      (200, 226, 245, 232), 0.6, cx)
    d.rectangle([10, 10, w - 11, h - 11], outline=(*STEEL, 75), width=1)
    for (bx, by, sx, sy) in [(10, 10, 1, 1), (w - 11, 10, -1, 1),
                             (10, h - 11, 1, -1), (w - 11, h - 11, -1, -1)]:
        d.line([(bx, by), (bx + sx * 22, by)], fill=(*ICE_BLUE, 195), width=2)
        d.line([(bx, by), (bx, by + sy * 22)], fill=(*ICE_BLUE, 195), width=2)

    frames = []
    for k in range(n_frames):
        ph = k / n_frames
        fr = ken_burns(base, ph, zoom_amp=0.055)
        # Subtle moonlit mist spilling through open gate
        fr = add_fog_band(fr, mist, ph, 0.56, 0.90, (0.40, 0.62, 0.80), strength=0.18)
        fr = apply_fire_flicker(fr, glows, ph, amp=0.44)
        rgba = Image.fromarray(np.clip(fr * 255, 0, 255).astype(np.uint8)).convert("RGBA")
        rgba = draw_embers(rgba, embers, ph)
        rgba = draw_snow(rgba, snow, ph)
        rgba = Image.alpha_composite(rgba, ov)
        frames.append(rgba.convert("RGB"))
    sz = save_animated_webp(frames, ROOT / "assets/hero/closing-gates.webp", fps=fps, quality=72)
    print(f"closing-gates.webp: {sz/1024:.0f} KB ({len(fires)} fires)")


def main():
    build_hero()
    build_oath_throne()
    build_generic_scene(
        "castle_black_intro.jpg", "assets/hero/castle-black-intro.webp", 900, 380, 32, 10.0,
        "CASTLE BLACK  ·  NORTHERN BORDER", "THE MAN BEHIND THE WALL",
        "B.Tech IT (AI Track) · MIT Academy of Engineering, Pune",
        badge="LIVE WATCH", cy=0.52, seed=300,
        snow_count=85, snow_wind=0.45, embers_per=7, fog=(0.35, 0.72, 0.16), fire_amp=0.44,
    )
    build_generic_scene(
        "armoury_winterfell.jpg", "assets/technologies/armoury-forge.webp", 900, 340, 30, 10.0,
        "THE FORGE & ARMOURY", "THE WATCHER'S ARSENAL",
        "Forged steel across programming, interface, intelligence, data and tooling.",
        badge="23 INSTRUMENTS", cy=0.50, seed=400,
        embers_per=9, motes_n=36, motes_color=(215, 232, 250),
        beams=[0.18, 0.68], fire_amp=0.45,
    )
    build_generic_scene(
        "proj_cybersentinel.jpg", "assets/projects/cybersentinel-wall.webp", 900, 400, 36, 10.0,
        "KINGDOM I  ·  THE WALL'S DEFENCE SYSTEM", "CYBERSENTINEL EDGE",
        "Offline-first, AI-assisted, explainable cybersecurity intelligence platform.",
        badge="V2.0 · ACTIVE BUILD", cy=0.48, seed=500,
        snow_count=95, snow_wind=1.45, snow_streak=True, embers_per=6,
        fog=(0.45, 0.85, 0.16), ravens=2, ice_veins=True, fire_amp=0.48,
    )
    build_generic_scene(
        "proj_medilens.jpg", "assets/projects/medilens-citadel.webp", 900, 400, 32, 10.0,
        "KINGDOM II  ·  THE MAESTERS' ARCHIVE", "MEDILENS AI+",
        "Context-aware multilingual medical report intelligence across 13 Indian languages.",
        badge="LIVE DEMO", cy=0.52, seed=600,
        motes_n=50, motes_color=(245, 222, 168), beams=[0.66],
        fog=(0.60, 0.90, 0.10), fire_amp=0.32,
    )
    build_generic_scene(
        "proj_netpulse.jpg", "assets/projects/netpulse-rookery.webp", 900, 400, 36, 10.0,
        "KINGDOM III  ·  THE RAVEN COMMUNICATION NETWORK", "NETPULSE",
        "Real Wi-Fi/LAN diagnostics, OSI root-cause engine & 15-scenario simulation lab.",
        badge="MIT · ZERO DEPS", cy=0.50, seed=700,
        snow_count=45, snow_wind=0.55, fog=(0.42, 0.82, 0.22),
        ravens=3, sequential_fires=True, fire_amp=0.52, fire_val_min=160,
    )
    build_generic_scene(
        "proj_ayushverse.jpg", "assets/projects/ayushverse-great-hall.webp", 900, 380, 30, 10.0,
        "KINGDOM IV  ·  THE GREAT HALL & COUNCIL", "AYUSHVERSE",
        "Cinematic personal archive crafted in vanilla HTML, CSS, JavaScript & GSAP.",
        badge="LIVE ARCHIVE", cy=0.50, seed=800,
        embers_per=6, motes_n=38, motes_color=(238, 225, 195),
        beams=[0.06, 0.22], fire_amp=0.36,
    )
    build_generic_scene(
        "proj_airscope.jpg", "assets/projects/airscope-observatory.webp", 900, 360, 36, 10.0,
        "KINGDOM V  ·  THE NORTHERN WIND OBSERVATORY", "AIRSCOPE LAB",
        "Open-source air-quality auditing & anomaly screening workbench on OpenAQ v3.",
        badge="APACHE 2.0 · LIVE", cy=0.48, seed=850,
        aurora=True, fog=(0.60, 0.96, 0.20), fire_amp=0.40,
    )
    # Distinct intimate apothecary crop of botanical folio + brass lens + glass vial
    build_generic_scene(
        "proj_medilens.jpg", "assets/projects/glucoguard-apothecary.webp", 900, 320, 30, 10.0,
        "KINGDOM VI  ·  THE APOTHECARY LEDGER", "GLUCOGUARD-T1D",
        "Educational Firebase PWA for the Indian Type 1 Diabetes dietary context.",
        badge="MIT · EDUCATIONAL", cx=0.37, cy=0.72, crop_scale=0.54, seed=880,
        motes_n=38, motes_color=(165, 232, 230), cool_tint=(0.86, 0.96, 1.06),
        fog=(0.65, 1.0, 0.12), fire_amp=0.25,
    )
    build_generic_scene(
        "dragonstone_archives.jpg", "assets/archives/dragonstone-archives.webp", 900, 420, 42, 12.0,
        "DRAGONSTONE  ·  ROYAL SEALS & LEDGERS", "THE ARCHIVES OF KNOWLEDGE",
        "Verified certifications, internships and competitive milestones.",
        badge="13 RECORDS", cy=0.48, seed=920,
        dragon=True, lightning=True, embers_per=6,
        fog=(0.55, 0.95, 0.18), accent=(216, 86, 102), fire_amp=0.46, quality=72,
    )
    build_generic_scene(
        "war_records_chamber.jpg", "assets/contributions/war-records-chamber.webp", 900, 340, 32, 10.0,
        "THE WAR COUNCIL CHAMBER", "RECORDS OF THE WATCH",
        "Live public GitHub telemetry refreshed directly from the repository.",
        badge="PUBLIC DATA ONLY", cy=0.54, seed=940,
        embers_per=4, fog=(0.18, 0.48, 0.14), map_beacons=True, fire_amp=0.38,
    )
    build_generic_scene(
        "winterfell_night.jpg", "assets/contributions/winterfell-night.webp", 900, 340, 32, 10.0,
        "WINTERFELL  ·  THE NORTH REMEMBERS", "THE WATCH NEVER RESTS",
        "Public contribution calendar & ranger crawler sweeping the northern grid.",
        badge="NIGHTLY SYNC", cy=0.50, seed=960,
        snow_count=85, snow_wind=0.55, fog=(0.45, 0.85, 0.18), ravens=2, fire_amp=0.30,
    )
    build_closing_gates()
    print("\nALL 14 CINEMATIC ANIMATED WEBPS GENERATED!")


if __name__ == "__main__":
    main()
