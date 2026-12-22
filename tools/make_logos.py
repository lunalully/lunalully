#!/usr/bin/env python3
"""make_logos.py — turns the official tool logos fetched from the internet
into 96px transparent PNGs stored in tools/art/logos/ and embedded into the
28x28 tech chips by tools/pieces.py.

Dev-only helper (Pillow, numpy + headless Chromium for the gobuster SVG).
Sources are documented in tools/art/CREDITS.md.

Usage: python3 tools/make_logos.py [--src /tmp/opencode/newround/icons]
"""
from __future__ import annotations

import base64
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "art", "logos")
SRC = "/tmp/opencode/newround/icons"
SIZE = 96


def fit_square(im: Image.Image, size: int = SIZE, pad: float = 0.06) -> Image.Image:
    im = im.convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    inner = int(size * (1 - 2 * pad))
    r = min(inner / im.width, inner / im.height)
    nw, nh = max(1, round(im.width * r)), max(1, round(im.height * r))
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(im, ((size - nw) // 2, (size - nh) // 2))
    return canvas


def monochrome(path: str, crop, color: str) -> Image.Image:
    im = Image.open(path).convert("RGBA").crop(crop)
    a = im.split()[3]
    out = Image.new("RGBA", im.size, color)
    out.putalpha(a)
    return out


def save(im: Image.Image, name: str):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".png")
    im.save(p, "PNG", optimize=True)
    print(f"{name}.png {im.size} {os.path.getsize(p)/1024:.1f} KB")


def render_svg(svg_path: str, out_png: str, size: int = 192):
    """Rasterise an SVG on a transparent canvas with headless Chromium."""
    import json
    import subprocess

    svg = open(svg_path, encoding="utf-8").read()
    html = f'<!doctype html><html><head><style>html,body{{margin:0;background:transparent}}svg{{display:block;width:{size}px;height:{size}px}}</style></head><body>{svg}</body></html>'
    tmp = "/tmp/_logo_render.html"
    open(tmp, "w", encoding="utf-8").write(html)
    script = r"""
const puppeteer = require('/tmp/opencode/tools/node_modules/puppeteer-core');
(async () => {
  const b = await puppeteer.launch({executablePath:'/usr/bin/chromium', headless:true, args:['--no-sandbox','--disable-gpu','--allow-file-access-from-files']});
  const p = await b.newPage();
  await p.setViewport({width: %d, height: %d, deviceScaleFactor: 1});
  await p.goto('file://%s', {waitUntil:'networkidle0'});
  await p.screenshot({path: %s, omitBackground: true, clip: {x:0, y:0, width:%d, height:%d}});
  await b.close();
})();
""" % (size, size, tmp, json.dumps(out_png), size, size)
    open("/tmp/_logo_render.js", "w").write(script)
    subprocess.run(["node", "/tmp/_logo_render.js"], check=True)


def main():
    global SRC
    if "--src" in sys.argv:
        SRC = sys.argv[sys.argv.index("--src") + 1]
    p = lambda f: os.path.join(SRC, f)

    # ProjectDiscovery marks (cropped from their official wordmark PNGs)
    save(fit_square(monochrome(p("nuclei.png"), (0, 0, 99, 91), "#EAD7FF")), "nuclei")
    save(fit_square(monochrome(p("subfinder.png"), (0, 0, 100, 90), "#8FD8FF")), "subfinder")
    save(fit_square(monochrome(p("httpx.png"), (426, 0, 596, 204), "#7CD8FF"), pad=0.1), "httpx")

    # katana: the purple blade that replaces the T in the official wordmark
    kat = Image.open(p("katana_a.png")).convert("RGBA")
    arr = np.asarray(kat).astype(int)
    sat = (arr[..., :3].max(axis=2) - arr[..., :3].min(axis=2)) > 38
    alpha = arr[..., 3] > 40
    ys, xs = np.where(sat & alpha)
    blade = kat.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    save(fit_square(blade, pad=0.04), "katana")

    # ffuf mascot
    ff = Image.open(p("ffuf_run.png")).convert("RGBA").crop((300, 6, 566, 276))
    save(fit_square(ff, pad=0.03), "ffuf")

    # caido official white mark
    save(fit_square(Image.open(p("caido_white.png")), pad=0.05), "caido")

    # sqlmap tarsier mascot (sqlmap.org)
    tar = Image.open(p("sqlmap_tarsier.png")).convert("RGBA")
    save(fit_square(tar, pad=0.02), "sqlmap")

    # nmap eye (cropped from nmap.org sitelogo, purple backdrop removed)
    nm = Image.open(p("nmap_sitelogo.png")).convert("RGB")
    a = np.asarray(nm).astype(int)
    bg = a[2, 2, :3]
    dist = np.abs(a - bg).sum(axis=2)
    eye = a[:62, 4:164]
    de = dist[:62, 4:164]
    rgba = np.zeros((eye.shape[0], eye.shape[1], 4), dtype=np.uint8)
    rgba[..., :3] = eye
    rgba[..., 3] = np.clip((de - 18) * 6, 0, 255)
    nmap_cut = Image.fromarray(rgba, "RGBA")
    save(fit_square(nmap_cut, pad=0.05), "nmap")

    # gobuster official logo (Kali tools copy of OJ/gobuster logo)
    tmp_png = "/tmp/_gobuster.png"
    render_svg(p("gobuster.svg"), tmp_png, 192)
    save(fit_square(Image.open(tmp_png), pad=0.04), "gobuster")


if __name__ == "__main__":
    main()
