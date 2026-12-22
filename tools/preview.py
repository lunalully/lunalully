#!/usr/bin/env python3
"""preview.py — build local, GitHub-like preview pages for README.md.

The profile README is rendered by GitHub inside a column that is 846 CSS px
wide on desktop (>= 1280 px viewport).  This script wraps README.md in a page
that mimics the profile README box (same column width, GitHub's Primer
markdown stylesheet, dark or light theme) so the layout can be checked
without publishing anything.

Usage:  python3 tools/preview.py            # writes preview/preview-{dark,light}.html
        (open those files in a browser, or screenshot them with Chromium)
"""
from __future__ import annotations

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = os.path.join(ROOT, "tools", "vendor")
OUT = os.path.join(ROOT, "preview")

PAGE = """<!doctype html>
<html lang="en" data-color-mode="{mode}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Luna Ferreira Reges — README preview ({mode})</title>
<style>{css}</style>
<style>
  html, body {{ margin: 0; padding: 0; }}
  body {{ background: {page_bg}; color: {fg};
         font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }}
  .page {{ max-width: 1280px; margin: 0 auto; padding: 24px 16px 60px; }}
  .fake-profile {{ display: flex; gap: 14px; align-items: center; margin: 0 0 16px; font-size: 13px; color: {muted}; }}
  .fake-profile .av {{ width: 32px; height: 32px; border-radius: 50%;
                       background: linear-gradient(135deg, #1f6feb, #43f59a); }}
  .fake-profile b {{ color: {fg}; font-size: 15px; }}
  .profile-box {{ border: 1px solid {border}; border-radius: 6px; background: {box_bg}; padding: 24px 32px 32px; }}
  .readme-head {{ display: flex; align-items: center; gap: 8px; color: {muted}; font-size: 13px;
                  border-bottom: 1px solid {border}; padding-bottom: 12px; margin-bottom: 16px; }}
  .readme-head b {{ color: {fg}; font-weight: 500; }}
  .readme-head .slash {{ opacity: .6; }}
  .markdown-body {{ max-width: 846px; margin: 0 auto; }}
  .markdown-body > p:first-child {{ margin-top: 0; }}
  .markdown-body > p:last-child {{ margin-bottom: 0; }}
  .markdown-body img {{ display: inline; }}
  @media (max-width: 900px) {{
    .page {{ padding: 12px 8px 40px; }}
    .profile-box {{ padding: 16px; }}
    .fake-profile, .readme-head {{ display: none; }}
  }}
</style>
</head>
<body>
<div class="page">
  <div class="fake-profile"><div class="av"></div><div><b>Luna Ferreira Reges</b> <span>lunalully</span></div></div>
  <div class="profile-box">
    <div class="readme-head"><span>&#128196;</span><span><b>lunalully</b> <span class="slash">/</span> <b>README.md</b></span></div>
    <article class="markdown-body">
{body}
    </article>
  </div>
</div>
</body>
</html>
"""

THEME = {
    "dark": dict(page_bg="#0d1117", box_bg="#0d1117", fg="#e6edf3", muted="#8b949e", border="#30363d"),
    "light": dict(page_bg="#ffffff", box_bg="#ffffff", fg="#1f2328", muted="#59636e", border="#d0d7de"),
}


def build(mode: str) -> str:
    body = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    # preview/ lives one level below the repo root, so local assets resolve via ../
    body = re.sub(r'src="assets/', 'src="../assets/', body)
    css = open(os.path.join(VENDOR, f"github-markdown-{mode}.css"), encoding="utf-8").read()
    html = PAGE.format(mode=mode, css=css, body=body, **THEME[mode])
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"preview-{mode}.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    return path


if __name__ == "__main__":
    for m in ("dark", "light"):
        print("wrote", os.path.relpath(build(m), ROOT))
