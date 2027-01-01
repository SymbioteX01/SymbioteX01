"""Generate a local dark GitHub-styled HTML preview page for visual QA."""
from __future__ import annotations

from pathlib import Path

from pixel_studio.cards.caption_builder import build_caption_html
from pixel_studio.cards.footer_builder import build_footer_html
from pixel_studio.models import RepoInfo


def build_preview_html(
    profile_cfg: dict,
    featured_left: RepoInfo,
    featured_right: RepoInfo,
    out_path: Path,
) -> Path:
    username = profile_cfg["username"]
    caption = build_caption_html(profile_cfg)
    footer = build_footer_html(username)
    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{username} — Pixel Studio README Preview</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 24px 16px;
    background: #0d1117;
    color: #e6edf3;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
  }}
  .readme-box {{
    max-width: 896px;
    margin: 0 auto;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 24px;
    background: #0d1117;
  }}
  .readme-file {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    color: #8b949e;
    margin-bottom: 14px;
  }}
  .block {{ margin: 0 0 12px 0; }}
  .block img {{ display: block; width: 100%; height: auto; }}
  .caption p, .footer p {{ margin: 6px 0 14px 0; font-size: 12.5px; color: #c9d1d9; line-height: 1.5; }}
  .caption a, .footer a {{ color: #58a6ff; text-decoration: none; }}
  .caption a:hover, .footer a:hover {{ text-decoration: underline; }}
  .projects-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin: 6px 0 12px 0;
  }}
  .projects-grid a {{ display: block; }}
  .projects-grid img {{ display: block; width: 100%; height: auto; }}
  .footer p {{ color: #8b949e; font-size: 11.5px; margin-top: 10px; }}
  @media (max-width: 600px) {{
    .readme-box {{ padding: 12px; }}
    .projects-grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
  <main class="readme-box">
    <div class="readme-file">{username} / README.md</div>
    <div class="block"><img src="../assets/room/pixel-room.gif" alt="Pixel Studio room"></div>
    <div class="caption">{caption}</div>
    <div class="block"><img src="../assets/cards/about.svg" alt="About"></div>
    <div class="block"><img src="../assets/cards/metrics.svg" alt="Metrics"></div>
    <div class="block"><img src="../assets/cards/projects-header.svg" alt="Projects"></div>
    <div class="projects-grid">
      <a href="{featured_left.url}"><img src="../assets/cards/project-left.svg" alt="{featured_left.name}"></a>
      <a href="{featured_right.url}"><img src="../assets/cards/project-right.svg" alt="{featured_right.name}"></a>
    </div>
    <div class="block"><img src="../assets/cards/activity.svg" alt="Activity"></div>
    <div class="footer">{footer}</div>
  </main>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_doc, encoding="utf-8", newline="\n")
    return out_path
