"""banner.py — builds assets/banner.svg (846 x 240 hero banner).

Identity: HEXRA — dark purple / stealth / OPSEC.
  * deep black-violet ground, one muted violet glow, faint grid + scanlines
  * right: dim violet moon, pagoda silhouette, drifting petals and the
    duotone-purple kunoichi cut-out (tools/art/kunoichi.webp)
  * left: terminal prompt, HEXRA wordmark, handle, discipline lines —
    all typography is outlined text (see svgkit), no glitch / rainbow chrome.

Palette: #08060D · #120B1C · #241336 · #7136A5 · #A78BC5 · #A09AA8 · #E8E3ED
"""
from __future__ import annotations

import base64
import math
import os
import random

from svgkit import (
    ART, BG, BG2, CJK, DIM, INK, LINE, MUTED, PANEL,
    RUSSO, STM, TEXT, VIOLET, VIOLET_DARK, VIOLET_DEEP, VIOLET_HI, VIOLET_MID,
    W, Canvas, circle, ellipse, g, glow, line, n, path, rect, text_width,
)

H = 240
ART_DIR = ART


def data_uri(relpath: str, mime: str) -> str:
    p = os.path.join(ART_DIR, relpath) if not os.path.isabs(relpath) else relpath
    with open(p, "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode("ascii")


# ---------------------------------------------------------------------------
# petals
# ---------------------------------------------------------------------------
def petal(cx, cy, r, color, rot=0.0, op=0.85):
    d = (
        f"M 0 {-r} C {r * 0.62} {-r * 0.85} {r * 0.78} {-r * 0.1} {r * 0.34} {r * 0.52} "
        f"L 0 {r * 0.86} L {-r * 0.34} {r * 0.52} C {-r * 0.78} {-r * 0.1} {-r * 0.62} {-r * 0.85} 0 {-r} Z"
    )
    return g(path(d, fill=color), f"translate({n(cx)} {n(cy)}) rotate({n(rot)})", opacity=op)


# ---------------------------------------------------------------------------
# pagoda silhouette (recoloured from the original scene)
# ---------------------------------------------------------------------------
def roof_d(cx, hw, yr, ye):
    return (
        f"M {n(cx - hw)} {n(ye - 3)} "
        f"C {n(cx - hw * 0.72)} {n(ye + 1.5)} {n(cx - hw * 0.52)} {n(ye + 1)} {n(cx - hw * 0.40)} {n(yr + 2)} "
        f"L {n(cx - hw * 0.27)} {n(yr)} L {n(cx + hw * 0.27)} {n(yr)} L {n(cx + hw * 0.40)} {n(yr + 2)} "
        f"C {n(cx + hw * 0.52)} {n(ye + 1)} {n(cx + hw * 0.72)} {n(ye + 1.5)} {n(cx + hw)} {n(ye - 3)} "
        f"L {n(cx + hw * 0.86)} {n(ye + 4.4)} L {n(cx - hw * 0.86)} {n(ye + 4.4)} Z"
    )


def build_pagoda(cx: float, dy: float) -> str:
    out = []
    sil = "#0A0613"
    tiers = [
        (92, 106, 30, 120, 14),
        (115, 130, 40, 146, 19),
        (140, 156, 50, 174, 25),
        (167, 184, 60, 209, 32),
    ]
    out.append(line(cx, 44 + dy, cx, 98 + dy, sil, 2.6))
    for yy, hw in [(53, 3.4), (59, 5), (65, 6.6), (71, 8.2), (77, 9.8), (84, 11.4)]:
        out.append(line(cx - hw, yy + dy, cx + hw, yy + dy, sil, 2.2))
    out.append(circle(cx, 42.5 + dy, 2.6, fill=sil))
    out.append(path(f"M {n(cx)} {n(34 + dy)} l 3.2 6 h -6.4 Z", fill=sil))
    for i, (yr, ye, hw, by, bw) in enumerate(tiers):
        out.append(rect(cx - bw, ye + dy + 2, bw * 2, by - ye - 2, fill=sil))
        out.append(path(roof_d(cx, hw, yr + dy, ye + dy), fill=sil))
        out.append(rect(cx - hw * 0.86, ye + dy + 2.2, hw * 1.72, 2.2, fill=VIOLET_DARK, opacity=0.95))
        wy = ye + dy + 5.6
        wh = min(7.4, by - ye - 6.0)
        k = 3 if i < 3 else 5
        span = bw * 2 - 8
        for j in range(k):
            wx = cx - bw + 4.4 + j * (span / max(1, k - 1)) - 1.0
            lit = (i, j) in [(1, 0), (2, 2), (3, 1), (3, 4)]
            out.append(rect(wx, wy, 2.2, wh, fill=VIOLET_HI if lit else VIOLET_DARK, opacity=0.62 if lit else 0.9))
    out.append(rect(cx - 40, 205 + dy, 80, 5.2, fill=sil))
    out.append(rect(cx - 31, 210.2 + dy, 62, 4.2, fill=sil))
    out.append(rect(cx - 23, 214.4 + dy, 46, 20, fill=sil))
    # quiet violet rim on the roof edges
    rims = []
    for (yr, ye, hw, by, bw) in tiers:
        rims.append(path(
            f"M {n(cx - hw)} {n(ye + dy - 3)} C {n(cx - hw * 0.72)} {n(ye + dy + 1.5)} "
            f"{n(cx - hw * 0.52)} {n(ye + dy + 1)} {n(cx - hw * 0.40)} {n(yr + dy + 2)} L {n(cx - hw * 0.27)} {n(yr + dy)}",
            stroke=VIOLET, sw=1.0, opacity=0.55,
        ))
        rims.append(path(
            f"M {n(cx + hw * 0.27)} {n(yr + dy)} L {n(cx + hw * 0.40)} {n(yr + dy + 2)} "
            f"C {n(cx + hw * 0.52)} {n(ye + dy + 1)} {n(cx + hw * 0.72)} {n(ye + dy + 1.5)} {n(cx + hw)} {n(ye + dy - 3)}",
            stroke=VIOLET_MID, sw=0.9, opacity=0.4,
        ))
    out.append("".join(rims))
    return "".join(out)


# ---------------------------------------------------------------------------
# background + scene
# ---------------------------------------------------------------------------
def build_scene(c: Canvas):
    out = []
    bg = c.lingrad("bnBg", [(0, BG), (0.55, "#0A0711"), (1, VIOLET_DARK)], 0, 0, 0.35, 1)
    out.append(rect(0, 0, W, H, fill=bg))

    # faint blueprint grid
    grid = []
    for gx in range(0, W + 1, 28):
        grid.append(line(gx, 0, gx, H, VIOLET, 0.7, 0.045, cap="butt"))
    for gy in range(4, H, 28):
        grid.append(line(0, gy, W, gy, VIOLET, 0.7, 0.035, cap="butt"))
    out.append("".join(grid))

    # single muted violet atmosphere
    haze = c.radgrad("bnHaze", [(0, VIOLET, 0.38), (0.55, VIOLET_DEEP, 0.16), (1, BG, 0)], 0.5, 0.5, 0.5)
    out.append(ellipse(646, 112, 285, 195, fill=haze))

    # moon
    mx, my = 648, 100
    halo = c.radgrad("bnMoonHalo", [(0, VIOLET_HI, 0.38), (0.42, VIOLET, 0.18), (1, BG, 0)], 0.5, 0.5, 0.5)
    c.d(
        '<radialGradient id="bnMoonDisc" cx="626" cy="80" r="78" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#6B4892"/><stop offset="0.45" stop-color="#4A2B6D"/>'
        '<stop offset="0.82" stop-color="#2E1A49"/><stop offset="1" stop-color="#241336"/>'
        "</radialGradient>"
    )
    c.d(f'<clipPath id="bnMoonClip"><circle cx="{mx}" cy="{my}" r="62"/></clipPath>')
    out.append(circle(mx, my, 138, fill=halo))
    out.append(circle(mx, my, 62, fill="url(#bnMoonDisc)"))
    craters = [
        (622, 82, 10, 7, -20, 0.30), (648, 72, 6, 5, 15, 0.22), (662, 96, 12, 9, -10, 0.30),
        (628, 112, 14, 10, 25, 0.26), (652, 124, 8, 6, 0, 0.24), (670, 114, 5, 4, 10, 0.20),
        (612, 98, 5, 4, 0, 0.22), (638, 90, 4, 3, 30, 0.20),
    ]
    cr = []
    for (cx, cy, rx, ry, rot, op) in craters:
        cr.append(ellipse(cx, cy, rx, ry, fill="#160D26", opacity=op, extra=f' transform="rotate({rot} {cx} {cy})"'))
        cr.append(ellipse(cx - 1.2, cy - 1.4, rx * 0.66, ry * 0.5, fill=VIOLET_HI, opacity=op * 0.28, extra=f' transform="rotate({rot} {cx} {cy})"'))
    out.append(f'<g clip-path="url(#bnMoonClip)">{"".join(cr)}</g>')
    out.append(circle(mx, my, 62, fill="none", stroke=VIOLET_HI, sw=1.1, opacity=0.38))
    out.append(circle(mx, my, 76, fill="none", stroke=VIOLET, sw=1.0, opacity=0.38, extra=' stroke-dasharray="86 24 12 32" transform="rotate(-42 648 100)"'))

    # pagoda silhouette
    out.append(build_pagoda(590, -22))

    # drifting petals
    fly = [
        (566, 52, 4.0, VIOLET_HI, 30, 0.50), (606, 34, 3.0, VIOLET_MID, 110, 0.42),
        (742, 34, 3.4, VIOLET_HI, 65, 0.45), (786, 58, 3.0, VIOLET, 140, 0.50),
        (530, 120, 2.8, VIOLET_MID, 80, 0.36), (704, 176, 3.2, VIOLET_HI, 55, 0.34),
        (806, 128, 2.8, VIOLET_HI, 15, 0.40), (818, 190, 3.4, VIOLET, 100, 0.38),
        (752, 92, 2.4, VIOLET_HI, 160, 0.32), (612, 170, 2.6, VIOLET, 25, 0.32),
        (778, 218, 3.0, VIOLET_MID, 70, 0.34), (682, 58, 2.4, VIOLET_HI, 130, 0.30),
    ]
    for (fx, fy, fr, col, rot, op) in fly:
        out.append(petal(fx, fy, fr, col, rot, op))
    return out


# ---------------------------------------------------------------------------
# character (duotone-purple cut-out, embedded as WebP data URI)
# ---------------------------------------------------------------------------
KUNOICHI = dict(x=656, y=-6, w=176, h=322)


def build_character(c: Canvas):
    out = []
    ch = KUNOICHI
    halo = c.radgrad("bnCharHalo", [(0, VIOLET, 0.44), (0.5, VIOLET_DEEP, 0.20), (1, BG, 0)], 0.5, 0.5, 0.5)
    out.append(ellipse(ch["x"] + ch["w"] * 0.5, 122, 138, 152, fill=halo))

    uri = data_uri("kunoichi.webp", "image/webp")
    out.append(f'<image href="{uri}" x="{ch["x"]}" y="{ch["y"]}" width="{ch["w"]}" height="{ch["h"]}" preserveAspectRatio="xMidYMid meet"/>')

    # bottom fade into the dark ground
    c.d('<linearGradient id="bnCharFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#08060D" stop-opacity="0"/><stop offset="0.55" stop-color="#08060D" stop-opacity="0.28"/><stop offset="1" stop-color="#08060D" stop-opacity="0.98"/></linearGradient>')
    out.append(rect(600, 148, 246, 92, fill="url(#bnCharFade)"))
    return out


# ---------------------------------------------------------------------------
# typography + minimal chrome
# ---------------------------------------------------------------------------
def draw_segments(c: Canvas, x, y, segs, font, size, ls=0.0):
    parts = []
    for text, fill in segs:
        if fill is None:
            x += float(text)
            continue
        parts.append(c.text(font, x, y, text, size, fill, ls=ls))
        x += text_width(font, text, size, ls)
    return "".join(parts), x


def build_text_and_chrome(c: Canvas):
    out = []

    # left readability fade (above the scene, below the text)
    c.d('<linearGradient id="bnLeftFade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#08060D" stop-opacity="0.99"/><stop offset="0.72" stop-color="#08060D" stop-opacity="0.95"/><stop offset="0.87" stop-color="#08060D" stop-opacity="0.55"/><stop offset="1" stop-color="#08060D" stop-opacity="0"/></linearGradient>')
    out.append(rect(0, 0, 596, H, fill="url(#bnLeftFade)"))

    # faint kanji watermark (忍 — endurance / shinobi), between copy and scene
    out.append(c.text(CJK, 470, 212, "忍", 86, VIOLET_HI, opacity=0.075))

    # terminal prompt
    px, py = 44, 46
    segs = [("lunalully@hexra", VIOLET_HI), (":", DIM), ("~", VIOLET), ("$", VIOLET_HI), (" whoami", TEXT)]
    prompt, x_end = draw_segments(c, px, py, segs, STM, 13.4, ls=0.3)
    out.append(prompt)
    cur = rect(x_end + 5, py - 12.4, 8.2, 14.6, 1.4, fill=VIOLET, opacity=0.95)
    out.append(glow(c, cur, 3.0, 0.55))

    # wordmark
    title = "HEXRA"
    tsize, tls = 100.0, 4.0
    base_x, base_y = 42.0, 136.0
    c.d(
        '<linearGradient id="bnTitleGrad" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#F4F0F8"/><stop offset="0.46" stop-color="#D8C8E8"/>'
        '<stop offset="0.8" stop-color="#A78BC5"/><stop offset="1" stop-color="#7A4DA3"/></linearGradient>'
    )

    def tstack(fill=None, dx=0.0, dy=0.0, op=None):
        raw = c.text(RUSSO, 0, 0, title, tsize, fill, ls=tls)
        return g(raw, f"translate({n(base_x + dx)} {n(base_y + dy)})", opacity=op)

    word = tstack("url(#bnTitleGrad)")
    out.append(g(tstack("#241336", 2.2, 2.2), opacity=0.9))
    out.append(glow(c, word, 7.0, 0.28))
    out.append(word)

    # handle beside the wordmark
    tw = text_width(RUSSO, title, tsize, tls)
    hx = base_x + tw + 18
    out.append(rect(hx, base_y - 30, 1.2, 30, 0.6, fill=VIOLET, opacity=0.55))
    out.append(c.text(STM, hx + 12, base_y - 2, "@lunalully", 13.6, MUTED, ls=0.7))

    # hairline
    rule_l = c.lingrad("bnRule", [(0, VIOLET, 0.85), (0.55, VIOLET, 0.35), (1, VIOLET, 0.0)], 0, 0, 1, 0)
    out.append(rect(44, 152.2, 540, 1.2, 0.6, fill=rule_l))
    out.append(path("M 44 148.2 l 4 4 -4 4 -4 -4 Z", fill=VIOLET_HI, opacity=0.85))

    # discipline line
    ssize, sls = 20.5, 2.4
    x1 = 44
    w1 = text_width(STM, "WEB / API", ssize, sls)
    sub_a = c.text(STM, x1, 182.0, "WEB / API", ssize, TEXT, ls=sls)
    sub_b = c.text(STM, x1 + w1 + 13, 182.0, "SECURITY RESEARCH", ssize, VIOLET_HI, ls=sls)
    out.append(sub_a + sub_b)

    # focus micro line
    micro = "APPLICATION SECURITY  ·  VULNERABILITY RESEARCH"
    out.append(c.text(STM, 44, 205.0, micro, 10.8, MUTED, ls=1.8))

    # minimal corner ticks + frame
    ticks = (
        path("M 16 44 V 16 H 44", stroke=VIOLET, sw=1.4, opacity=0.55, join="miter", cap="butt")
        + path("M 802 224 H 830 V 196", stroke=VIOLET, sw=1.4, opacity=0.45, join="miter", cap="butt")
        + rect(13.4, 13.4, 4.2, 4.2, 0.8, fill=VIOLET_HI, opacity=0.75)
    )
    out.append(ticks)
    return out


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------
def build_banner() -> Canvas:
    c = Canvas(W, H, "HEXRA — Web / API security research", "Dark purple stealth banner: hooded kunoichi under a violet moon and pagoda silhouette, terminal prompt and HEXRA wordmark.")
    c.d(f'<clipPath id="bnClip"><rect x="0" y="0" width="{W}" height="{H}"/></clipPath>')
    out = ['<g clip-path="url(#bnClip)">']
    out += build_scene(c)
    out += build_character(c)
    out += build_text_and_chrome(c)
    c.add(*out)
    # global scanline texture + outer border
    c.d('<pattern id="bnScan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#7136A5" opacity="0.04"/></pattern>')
    c.add(rect(0, 0, W, H, fill="url(#bnScan)"))
    c.add(rect(0.5, 0.5, W - 1, H - 1, fill="none", stroke="#241336", sw=1))
    c.add("</g>")
    return c


if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(ART), "..", "assets"), exist_ok=True)
    build_banner().save("banner.svg")
    print("banner built")
