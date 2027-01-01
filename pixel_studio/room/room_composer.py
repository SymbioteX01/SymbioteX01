"""Compose a single complete frame of the Pixel Studio room."""
from __future__ import annotations

from PIL import Image

from pixel_studio.canvas.buffer import PixelBuffer
from pixel_studio.canvas.scale import scale_nearest
from pixel_studio.models import CommitEntry, LanguageEntry
from pixel_studio.palette import Palette
from pixel_studio.room.baseboard import draw_baseboard
from pixel_studio.room.bookshelf_layout import draw_language_books
from pixel_studio.room.cat_body import draw_cat_body
from pixel_studio.room.cat_ears import draw_cat_ears
from pixel_studio.room.cat_head import draw_cat_head
from pixel_studio.room.cat_stripe import draw_cat_stripe
from pixel_studio.room.cat_tail import draw_cat_tail
from pixel_studio.room.cat_zzz import draw_cat_zzz
from pixel_studio.room.chair_back import draw_chair_back
from pixel_studio.room.chair_base import draw_chair_base
from pixel_studio.room.chair_seat import draw_chair_seat
from pixel_studio.room.chair_stem import draw_chair_stem
from pixel_studio.room.clock_face import draw_clock_face
from pixel_studio.room.clock_hands import draw_clock_hands
from pixel_studio.room.clock_rim import draw_clock_rim
from pixel_studio.room.clock_ticks import draw_clock_ticks
from pixel_studio.room.constants import DEFAULT_SCALE, ROOM_H, ROOM_W
from pixel_studio.room.desk_edge import draw_desk_edge
from pixel_studio.room.desk_legs import draw_desk_legs
from pixel_studio.room.desk_top import draw_desk_top
from pixel_studio.room.floor_base import draw_floor_base
from pixel_studio.room.floor_planks import draw_floor_planks
from pixel_studio.room.floor_seams import draw_floor_seams
from pixel_studio.room.floor_shadow import draw_floor_shadows
from pixel_studio.room.lamp_cone import draw_lamp_cone
from pixel_studio.room.lamp_glow import draw_lamp_glow
from pixel_studio.room.lamp_shade import draw_lamp_shade
from pixel_studio.room.monitor_bezel import draw_monitor_bezel
from pixel_studio.room.monitor_outer import draw_monitor_outer
from pixel_studio.room.monitor_screen import draw_monitor_screen
from pixel_studio.room.monitor_scrollbar import draw_monitor_scrollbar
from pixel_studio.room.monitor_stand import draw_monitor_stand
from pixel_studio.room.mug_body import draw_mug_body
from pixel_studio.room.mug_handle import draw_mug_handle
from pixel_studio.room.mug_steam import draw_mug_steam
from pixel_studio.room.nameplate_text import draw_nameplate
from pixel_studio.room.plant_leaves import draw_plant_leaves
from pixel_studio.room.plant_pot import draw_plant_pot
from pixel_studio.room.plant_soil import draw_plant_soil
from pixel_studio.room.plant_stem import draw_plant_stem
from pixel_studio.room.room_credit import draw_room_credit
from pixel_studio.room.shelf_lower import draw_shelf_lower
from pixel_studio.room.shelf_upper import draw_shelf_upper
from pixel_studio.room.terminal_prompt import build_terminal_lines
from pixel_studio.room.terminal_scroll import render_terminal_overlay
from pixel_studio.room.wall_base import draw_wall_base
from pixel_studio.room.wall_stripes import draw_wall_stripes
from pixel_studio.room.wall_vignette import draw_wall_vignette
from pixel_studio.room.weather.clear_day import draw_clear_day
from pixel_studio.room.weather.clear_night import draw_clear_night
from pixel_studio.room.weather.cloudy import draw_cloudy
from pixel_studio.room.weather.fog import draw_fog
from pixel_studio.room.weather.rain import draw_rain
from pixel_studio.room.weather.snow import draw_snow
from pixel_studio.room.weather.storm import draw_storm
from pixel_studio.room.window_frame import draw_window_frame
from pixel_studio.room.window_glass_glare import draw_window_glare
from pixel_studio.room.window_muntins import draw_window_muntins
from pixel_studio.room.window_sill import draw_window_sill

WEATHER_DRAWERS = {
    "clear_night": draw_clear_night,
    "clear_day": draw_clear_day,
    "cloudy": draw_cloudy,
    "rain": draw_rain,
    "snow": draw_snow,
    "fog": draw_fog,
    "storm": draw_storm,
}


def render_room_frame(
    palette: Palette,
    nameplate_text: str,
    commits: list[CommitEntry],
    languages: list[LanguageEntry],
    weather_mode: str = "clear_night",
    frame: int = 0,
    total_frames: int = 32,
    hour: int = 12,
    minute: int = 0,
    scale: int = DEFAULT_SCALE,
    watermark: str = "SYMBIOTEX01",
    max_books: int = 5,
) -> Image.Image:
    buf = PixelBuffer(ROOM_W, ROOM_H, fill=palette.room_rgba("wall_base"))

    # Background architecture
    draw_wall_base(buf, palette)
    draw_wall_stripes(buf, palette)
    draw_wall_vignette(buf, palette)
    draw_baseboard(buf, palette)
    draw_floor_base(buf, palette)
    draw_floor_planks(buf, palette)
    draw_floor_seams(buf, palette)
    draw_floor_shadows(buf, palette)

    # Window & weather scene clipped strictly to inner pane bounds
    wx, wy, ww, wh = draw_window_frame(buf, palette)
    buf.set_clip(wx, wy, ww, wh)
    drawer = WEATHER_DRAWERS.get(weather_mode, draw_clear_night)
    drawer(buf, palette, frame, wx, wy, ww, wh)
    draw_window_glare(buf, weather_mode)
    buf.clear_clip()
    draw_window_muntins(buf, palette)
    draw_window_sill(buf, palette)

    # Potted plant
    draw_plant_stem(buf, palette)
    draw_plant_leaves(buf, palette)
    draw_plant_pot(buf, palette)
    draw_plant_soil(buf, palette)

    # Nameplate & lamp
    draw_nameplate(buf, palette, nameplate_text)
    draw_lamp_cone(buf, palette)
    draw_lamp_glow(buf, palette)
    draw_lamp_shade(buf, palette)

    # Monitor base & screen (draw terminal before foreground mug/chair overlap)
    draw_monitor_stand(buf, palette)
    draw_monitor_outer(buf, palette)
    draw_monitor_bezel(buf, palette)
    draw_monitor_screen(buf, palette)
    draw_monitor_scrollbar(buf, palette, frame, total_frames)

    # Desk base (mug & foreground chair drawn after terminal overlay so they sit in front)
    draw_desk_legs(buf, palette)
    draw_desk_top(buf, palette)
    draw_desk_edge(buf, palette)

    # Clock & shelves & language books
    draw_clock_rim(buf, palette)
    draw_clock_face(buf, palette)
    draw_clock_ticks(buf, palette)
    draw_clock_hands(buf, palette, hour=hour, minute=minute)
    sx, sy = draw_shelf_upper(buf, palette)
    draw_language_books(buf, languages, shelf_x=sx, shelf_y=sy, max_books=max_books)
    draw_shelf_lower(buf, palette)

    # Sleeping orange cat
    draw_cat_tail(buf, palette, frame)
    draw_cat_body(buf, palette)
    draw_cat_stripe(buf, palette)
    draw_cat_head(buf, palette)
    draw_cat_ears(buf, palette)
    draw_cat_zzz(buf, palette, frame)

    # Tiny muted room label
    if watermark:
        draw_room_credit(buf, palette, watermark)

    # Scale with crisp nearest-neighbor interpolation, draw terminal commits inside screen
    scaled = scale_nearest(buf.to_image(), scale)
    lines = build_terminal_lines(commits)
    with_terminal = render_terminal_overlay(scaled, palette, lines, frame, total_frames, scale=scale)

    # Foreground props overlapping bottom edge of monitor (matching reference Reel!)
    fg = PixelBuffer(ROOM_W, ROOM_H, fill=(0, 0, 0, 0))
    draw_mug_body(fg, palette)
    draw_mug_handle(fg, palette)
    draw_mug_steam(fg, palette, frame)
    draw_chair_base(fg, palette)
    draw_chair_stem(fg, palette)
    draw_chair_seat(fg, palette)
    draw_chair_back(fg, palette)
    fg_scaled = scale_nearest(fg.to_image(), scale)
    out = with_terminal.convert("RGBA")
    out.alpha_composite(fg_scaled)
    return out
