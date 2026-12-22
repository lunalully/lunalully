#!/usr/bin/env python3
"""preview.py — render README.md exactly like GitHub does and wrap it in a
local, GitHub-like page for visual QA.

How it works:
  1. POST README.md to GitHub's Markdown API (mode=gfm, context=lunalully/lunalully).
     This runs GitHub's real GFM pipeline + HTML sanitizer, so the HTML we get
     back is exactly what github.com will emit for the README.
  2. Save the sanitized fragment (preview/github-rendered.html).
  3. Wrap it with GitHub's Primer markdown stylesheet (tools/vendor) in a
     846 px profile-README column -> preview/preview-dark.html / -light.html.

Auth: uses GITHUB_TOKEN / GH_TOKEN if set, otherwise the `gh` CLI, otherwise
re-uses the existing preview/github-rendered.html fragment.

Usage:  python3 tools/preview.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = os.path.join(ROOT, "tools", "vendor")
OUT = os.path.join(ROOT, "preview")
CACHE = os.path.join(OUT, "github-rendered.html")


def github_markdown(text: str) -> str:
    payload = json.dumps({"text": text, "mode": "gfm", "context": "lunalully/lunalully"})
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    try:
        if token:
            req = urllib.request.Request(
                "https://api.github.com/markdown",
                data=payload.encode(),
                headers={
                    "Authorization": f"bearer {token}",
                    "Content-Type": "application/json",
                    "Accept": "application/vnd.github+json",
                    "User-Agent": "preview-builder",
                },
            )
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8")
        p = subprocess.run(
            ["gh", "api", "-X", "POST", "/markdown", "--input", "-"],
            input=payload, capture_output=True, text=True, timeout=60,
        )
        if p.returncode == 0 and p.stdout.strip():
            return p.stdout
        print("preview: gh api failed:", p.stderr.strip()[:200], file=sys.stderr)
    except Exception as e:  # noqa: BLE001
        print("preview: GitHub markdown API unavailable:", e, file=sys.stderr)
    if os.path.exists(CACHE):
        print("preview: re-using cached", os.path.relpath(CACHE, ROOT), file=sys.stderr)
        return open(CACHE, encoding="utf-8").read()
    raise SystemExit("preview: could not render markdown (no token/gh/cache)")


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
                       background: linear-gradient(135deg, #a855f7, #00f5ff); }}
  .fake-profile b {{ color: {fg}; font-size: 15px; }}
  .profile-box {{ border: 1px solid {border}; border-radius: 6px; background: {box_bg}; padding: 24px 32px 32px; }}
  .readme-head {{ display: flex; align-items: center; gap: 8px; color: {muted}; font-size: 13px;
                  border-bottom: 1px solid {border}; padding-bottom: 12px; margin-bottom: 16px; }}
  .readme-head b {{ color: {fg}; font-weight: 500; }}
  .readme-head .slash {{ opacity: .6; }}
  .markdown-body {{ max-width: 846px; margin: 0 auto; }}
  .markdown-body > :first-child {{ margin-top: 0 !important; }}
  .markdown-body > :last-child {{ margin-bottom: 0 !important; }}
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


def build():
    src = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    html = github_markdown(src)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(VENDOR, exist_ok=True)
    with open(CACHE, "w", encoding="utf-8") as fh:
        fh.write(html)
    # preview/ is one level below the repo root: local assets resolve through ../
    body = html.replace('src="assets/', 'src="../assets/').replace('href="assets/', 'href="../assets/')
    for mode in ("dark", "light"):
        css = open(os.path.join(VENDOR, f"github-markdown-{mode}.css"), encoding="utf-8").read()
        page = PAGE.format(mode=mode, css=css, body=body, **THEME[mode])
        with open(os.path.join(OUT, f"preview-{mode}.html"), "w", encoding="utf-8") as fh:
            fh.write(page)
        print("wrote preview/preview-%s.html" % mode)
    return html


if __name__ == "__main__":
    build()
