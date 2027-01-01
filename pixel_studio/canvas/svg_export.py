"""Run-length-encoded SVG pixel-grid serializer."""
from __future__ import annotations

from pixel_studio.canvas.buffer import PixelBuffer


def buffer_to_svg_rects(buf: PixelBuffer, scale: int = 1, ox: int = 0, oy: int = 0) -> list[str]:
    rects: list[str] = []
    for y in range(buf.height):
        x = 0
        while x < buf.width:
            r, g, b, a = buf.get_pixel(x, y)
            if a == 0:
                x += 1
                continue
            start = x
            while x < buf.width and buf.get_pixel(x, y) == (r, g, b, a):
                x += 1
            hex_c = f"#{r:02X}{g:02X}{b:02X}"
            rw = (x - start) * scale
            op = f' fill-opacity="{a / 255:.2f}"' if a < 255 else ""
            rects.append(
                f'<rect x="{ox + start * scale}" y="{oy + y * scale}" width="{rw}" height="{scale}" fill="{hex_c}"{op}/>'
            )
    return rects
