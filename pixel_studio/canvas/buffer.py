"""Pure-Python deterministic RGBA PixelBuffer with optional clip bounds."""
from __future__ import annotations

from PIL import Image

from pixel_studio.canvas.color import RGBA, blend_pixel


class PixelBuffer:
    def __init__(self, width: int, height: int, fill: RGBA = (0, 0, 0, 255)) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Canvas dimensions must be positive")
        self.width = int(width)
        self.height = int(height)
        self._data: list[RGBA] = [fill] * (self.width * self.height)
        self._clip: tuple[int, int, int, int] = (0, 0, self.width, self.height)

    def copy(self) -> PixelBuffer:
        dup = PixelBuffer.__new__(PixelBuffer)
        dup.width = self.width
        dup.height = self.height
        dup._data = list(self._data)
        dup._clip = self._clip
        return dup

    def set_clip(self, x: int, y: int, w: int, h: int) -> None:
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        self._clip = (x0, y0, x1, y1)

    def clear_clip(self) -> None:
        self._clip = (0, 0, self.width, self.height)

    def get_pixel(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self._data[y * self.width + x]
        return (0, 0, 0, 0)

    def set_pixel(self, x: int, y: int, color: RGBA) -> None:
        x0, y0, x1, y1 = self._clip
        if x0 <= x < x1 and y0 <= y < y1:
            idx = y * self.width + x
            if color[3] >= 255:
                self._data[idx] = (color[0], color[1], color[2], 255)
            elif color[3] > 0:
                self._data[idx] = blend_pixel(self._data[idx], color)

    def fill_rect(self, x: int, y: int, w: int, h: int, color: RGBA) -> None:
        x0, y0, x1, y1 = self._clip
        rx0 = max(x0, int(x))
        ry0 = max(y0, int(y))
        rx1 = min(x1, int(x) + int(w))
        ry1 = min(y1, int(y) + int(h))
        if rx0 >= rx1 or ry0 >= ry1:
            return
        if color[3] >= 255:
            solid = (color[0], color[1], color[2], 255)
            row_len = rx1 - rx0
            fill_row = [solid] * row_len
            for py in range(ry0, ry1):
                base = py * self.width
                self._data[base + rx0 : base + rx1] = fill_row
        elif color[3] > 0:
            for py in range(ry0, ry1):
                base = py * self.width
                for px in range(rx0, rx1):
                    self._data[base + px] = blend_pixel(self._data[base + px], color)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.width, self.height))
        img.putdata(self._data)
        return img
