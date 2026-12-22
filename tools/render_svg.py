#!/usr/bin/env python3
"""Render an SVG asset to PNG through headless Chromium (for visual QA).

usage: render_svg.py assets/banner.svg out.png [--bg #0D1117] [--scale 2] [--pad 12]
"""
import argparse, os, re, subprocess, sys, tempfile
from PIL import Image

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("out")
    ap.add_argument("--bg", default="#0D1117")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--pad", type=int, default=0)
    ap.add_argument("--crop", default=None, help="x,y,w,h in css px")
    a = ap.parse_args()
    svg_path = os.path.abspath(a.svg)
    head = open(svg_path, encoding="utf-8").read(600)
    m = re.search(r'width="([\d.]+)" height="([\d.]+)"', head)
    w, h = float(m.group(1)), float(m.group(2))
    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;background:{a.bg};}}
.wrap{{padding:{a.pad}px;display:inline-block;line-height:0}}
img{{display:block;width:{w}px;height:{h}px}}
</style></head><body><div class="wrap"><img src="file://{svg_path}"></div></body></html>'''
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, dir="/tmp/opencode")
    tmp.write(html); tmp.close()
    ow = int(round((w + 2 * a.pad)))
    oh = int(round((h + 2 * a.pad)))
    cmd = ["chromium", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
           "--allow-file-access-from-files", f"--force-device-scale-factor={a.scale}",
           f"--window-size={ow},{oh}", f"--screenshot={a.out}", f"file://{tmp.name}"]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    os.unlink(tmp.name)
    if a.crop:
        x, y, cw, ch = [float(v) for v in a.crop.split(",")]
        im = Image.open(a.out)
        im.crop((int((x + a.pad) * a.scale), int((y + a.pad) * a.scale), int((x + cw + a.pad) * a.scale), int((y + ch + a.pad) * a.scale))).save(a.out)
    print("rendered", a.out)

if __name__ == "__main__":
    main()
