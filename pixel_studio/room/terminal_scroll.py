"""Draw smoothly scrolling terminal commit lines clipped strictly inside monitor bezel."""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont

from pixel_studio.palette import Palette
from pixel_studio.room.constants import DEFAULT_SCALE


def _load_mono_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/cour.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    )
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_terminal_overlay(
    img: Image.Image,
    palette: Palette,
    lines: list[tuple[str, str]],
    frame: int,
    total_frames: int,
    scale: int = DEFAULT_SCALE,
) -> Image.Image:
    """Composite crisp monospace scrolling lines inside the scaled monitor screen."""
    sx = 121 * scale + 3
    sy = 40 * scale + 3
    sw = 84 * scale - 9
    sh = 42 * scale - 6

    layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    font_size = max(10, int(round(12 * (scale / 3))))
    font = _load_mono_font(font_size)
    line_h = max(14, int(round(16 * (scale / 3))))

    cycle_lines = list(lines)
    # Scroll smoothly upward through 2 full lines across the seamless loop
    # To guarantee zero jump when wrapping back to frame 0, scroll an exact multiple
    total_px = len(cycle_lines) * line_h
    scroll_px = int(round((frame / max(1, total_frames)) * total_px))

    prompt_col = palette.room_rgba("monitor_prompt")
    commit_col = palette.room_rgba("monitor_commit")

    # Draw two stacked copies for seamless wrap
    for copy_idx in range(2):
        base_y = copy_idx * total_px - scroll_px
        for i, (kind, text) in enumerate(cycle_lines):
            ly = base_y + i * line_h
            if -line_h <= ly <= sh:
                color = prompt_col if kind == "prompt" else commit_col
                draw.text((2, ly), text, fill=color, font=font)

    out = img.convert("RGBA")
    out.alpha_composite(layer, dest=(sx, sy))
    return out
