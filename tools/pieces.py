"""pieces.py — supporting SVG components for the redesigned profile README.

Generates:
  assets/divider.svg             neon section rail (transparent bg)
  assets/badge-01..07.svg        inline section badges used inside real <h2>
  assets/icon-web/api/appsec/offsec.svg   discipline icons for <h3>
  assets/icon-lunatic.svg / icon-koffuster.svg   project marks
  assets/icon-github/linkedin/portfolio.svg      uplink marks
  assets/tech/<tool>.svg         individual tech logo chips (+ dot-*.svg)
  assets/field-notes.svg         torii / Fuji line-art + sourced swordswoman
  assets/telemetry.svg           activity sparkline + language donut (no text)
  assets/footer-ornament.svg     closing ornament
"""
from __future__ import annotations

import base64
import math
import os
import random

from brand_icons import ICONS
from svgkit import (
    ART, BG, BG2, CHAKRA, CJK, CYAN, CYAN_DK, DIM, GREEN, GREEN_DK, INK, JBM, LINE,
    MAGENTA, MAGENTA_DK, MUTED, ORANGE, ORANGE_DK, PANEL, STM, TEXT, VIOLET,
    VIOLET_DARK, VIOLET_DEEP, VIOLET_HI, VIOLET_INK, VIOLET_MID, W, Canvas, bgfill,
    chip_frame, circle, ellipse, g, glow, icon, line, n, path, rect, text_width,
)
from svgkit import (
    ICON_API, ICON_ARROW, ICON_BARS, ICON_CODE, ICON_CPU, ICON_DOC, ICON_GLOBE,
    ICON_GITHUB, ICON_LAYERS, ICON_LINKEDIN, ICON_NINJA, ICON_SHIELD, ICON_TARGET,
    ICON_TERMINAL, ICON_UPLINK, ICON_WRENCH,
)

LANG_COLORS = {
    "Python": VIOLET, "Go": GREEN, "HTML": ORANGE, "CSS": CYAN, "TypeScript": "#C4B5FD",
    "Shell": MAGENTA, "JavaScript": "#FACC15", "C": "#94A3B8", "Others": "#5F6780",
}
LANG_FALLBACK = ["#818CF8", "#F472B6", "#2DD4BF", "#FBBF24"]


def data_uri(relpath: str, mime: str) -> str:
    p = os.path.join(ART, relpath)
    with open(p, "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode("ascii")


# ===========================================================================
# divider
# ===========================================================================
def build_divider():
    Wc, Hc = 846, 22
    c = Canvas(Wc, Hc, "Neon divider")
    gline = c.lingrad(
        "dvLine",
        [(0, VIOLET, 0.9), (0.38, MAGENTA, 0.7), (0.74, CYAN, 0.5), (1, CYAN, 0.0)],
        14, 0, 846, 0, "userSpaceOnUse",
    )
    rail = (
        path("M 64 13.6 H 512 l 7 3.0 H 830", stroke=gline, sw=1.5, join="miter", cap="butt")
        + path("M 250 16.6 H 470", stroke=VIOLET, sw=1.0, opacity=0.32, join="miter", cap="butt")
    )
    c.add(glow(c, rail, 2.6, 0.5))
    # left hatch cluster
    lh = []
    for i in range(3):
        x0 = 16 + i * 11
        lh.append(path(f"M {x0} 15.6 L {x0 + 6} 6.6 H {x0 + 11.5} L {x0 + 5.5} 15.6 Z", fill=VIOLET if i < 2 else MAGENTA, opacity=0.92))
    lh.append(path("M 52 11.2 l 4.2 4.2 -4.2 4.2 -4.2 -4.2 Z", fill=CYAN, opacity=0.9))
    c.add(glow(c, "".join(lh), 2.6, 0.5))
    # right HUD cluster
    rh = (
        path("M 636 6.0 H 668 L 660 10.4 H 628 Z", fill=VIOLET, opacity=0.75)
        + path("M 678 6.0 H 712 L 704 10.4 H 670 Z", fill=ORANGE, opacity=0.9)
        + path("M 722 6.6 H 744 L 738 9.6 H 716 Z", fill=MAGENTA, opacity=0.8)
        + path("M 752 6.6 H 760 L 754 9.6 H 746 Z", fill=CYAN, opacity=0.8)
        + circle(772, 8.2, 2.0, fill=GREEN, opacity=0.85)
    )
    c.add(glow(c, rh, 2.4, 0.5))
    c.add(c.text(STM, 782, 10.6, "0x7F", 7.4, "#6F7A96", ls=1.2))
    c.save("divider.svg")


# ===========================================================================
# icons / badges
# ===========================================================================
def _chip_icon(c: Canvas, key: str, color: str, glyph: str, title: str, size: int = 28, glyph_size: float = 15.5, tone: float = 0.24):
    c = Canvas(size, size, title)
    r = size * 0.25
    c.add(chip_frame(c, 1, 1, size - 2, size - 2, r, color, fill=BG2, tone=tone, border=0.86, glow_op=0.42, sw=1.2))
    c.add(rect(2.6, 2.2, size - 5.2, 0.9, 0.45, fill="#FFFFFF", opacity=0.16))
    gs = glyph_size
    art = f'<g color="{color}">{icon(glyph, (size - gs) / 2, (size - gs) / 2, gs)}</g>'
    c.add(glow(c, art, 1.8, 0.5))
    c.save(key)


def build_icons():
    # section badges (used inline in real <h2> headings)
    _chip_icon(Canvas(1, 1, "x"), "badge-01.svg", VIOLET, ICON_TARGET, "01 // Profile", 30, 16.5)
    _chip_icon(Canvas(1, 1, "x"), "badge-02.svg", VIOLET, ICON_LAYERS, "02 // Security Disciplines", 30, 16.5)
    _chip_icon(Canvas(1, 1, "x"), "badge-03.svg", CYAN, ICON_CPU, "03 // Technical Environment", 30, 16.5)
    _chip_icon(Canvas(1, 1, "x"), "badge-04.svg", GREEN, ICON_CODE, "04 // Research & Tooling", 30, 16.5)
    _chip_icon(Canvas(1, 1, "x"), "badge-05.svg", MAGENTA, ICON_DOC, "05 // Field Notes", 30, 16.5)
    _chip_icon(Canvas(1, 1, "x"), "badge-06.svg", CYAN, ICON_BARS, "06 // Telemetry", 30, 16.5)
    _chip_icon(Canvas(1, 1, "x"), "badge-07.svg", MAGENTA, ICON_UPLINK, "07 // Uplink", 30, 16.5)
    # discipline icons
    _chip_icon(Canvas(1, 1, "x"), "icon-web.svg", VIOLET, ICON_GLOBE, "Web Application Security", 24, 13.2, 0.24)
    _chip_icon(Canvas(1, 1, "x"), "icon-api.svg", GREEN, ICON_API, "API Security", 24, 13.6, 0.22)
    _chip_icon(Canvas(1, 1, "x"), "icon-appsec.svg", ORANGE, ICON_SHIELD, "Application Security", 24, 13.6, 0.22)
    _chip_icon(Canvas(1, 1, "x"), "icon-offsec.svg", MAGENTA, ICON_NINJA, "Offensive Research", 24, 14.0, 0.22)
    # project icons
    _chip_icon(Canvas(1, 1, "x"), "icon-lunatic.svg", GREEN, ICON_TERMINAL, "Lunatic", 26, 14.4, 0.22)
    _chip_icon(Canvas(1, 1, "x"), "icon-koffuster.svg", VIOLET, ICON_WRENCH, "Koffuster", 26, 14.4, 0.24)
    # uplink icons
    _chip_icon(Canvas(1, 1, "x"), "icon-github.svg", VIOLET, ICON_GITHUB, "GitHub", 24, 13.4, 0.24)
    _chip_icon(Canvas(1, 1, "x"), "icon-linkedin.svg", CYAN, ICON_LINKEDIN, "LinkedIn", 24, 13.4, 0.2)
    _chip_icon(Canvas(1, 1, "x"), "icon-portfolio.svg", ORANGE, ICON_GLOBE, "Portfolio", 24, 13.4, 0.22)


# ===========================================================================
# tech logo chips (individual inline images + telemetry language dots)
# ===========================================================================
def brand_art(name: str, x: float, y: float, size: float, fill: str) -> str:
    _, d = ICONS[name]
    return icon(path(d, fill=fill), x, y, size, view=24)


def tech_chip(c: Canvas, kind: str, x: float, y: float, s: float):
    r = s * 0.25
    lx = x + s * 0.19
    ly = y + s * 0.19
    inner = s * 0.62
    cx, cy = x + s / 2, y + s / 2

    def base(fill=BG2, stroke=VIOLET, sop=0.5, tone=0.14):
        gid = c.lingrad(c.new_id("tg"), [(0, stroke, tone), (0.6, stroke, 0.03), (1, stroke, 0.0)], 0, 0, 1, 1)
        return (
            rect(x, y, s, s, r, fill=fill)
            + rect(x, y, s, s, r, fill=gid)
            + rect(x, y, s, s, r, fill="none", stroke=stroke, sw=1.0, opacity=sop)
            + rect(x + 1.8, y + 1.3, s - 3.6, 0.8, 0.4, fill="#FFFFFF", opacity=0.14)
        )

    if kind == "python":
        yellow = brand_art("python", lx, ly, inner, "#FFD43B")
        blue = brand_art("python", lx, ly, inner, "#4B8BBE")
        cid = c.new_id("pyc")
        c.d(f'<clipPath id="{cid}"><path d="M {n(lx)} {n(ly)} H {n(lx + inner)} L {n(lx)} {n(ly + inner)} Z"/></clipPath>')
        art = base("#101018", "#3776AB", 0.6, 0.2) + yellow + f'<g clip-path="url(#{cid})">{blue}</g>'
    elif kind == "go":
        art = base("#0D1622", "#00ADD8", 0.5, 0.18) + brand_art("go", lx - 0.3, ly + 0.2, inner + 0.6, "#3FB8F2")
    elif kind == "bash":
        ts = s * 0.46
        w1 = text_width(STM, ">", ts)
        w2 = text_width(STM, "_", ts)
        tx = cx - (w1 + w2 + 0.6) / 2
        art = base("#11131C", "#8B93A8", 0.5, 0.1) + c.text(STM, tx, cy + ts * 0.35, ">", ts, TEXT) + c.text(STM, tx + w1 + 0.6, cy + ts * 0.35, "_", ts, GREEN)
    elif kind == "c":
        art = base("#1B1118", "#EF5B63", 0.5, 0.16) + brand_art("c", lx, ly, inner, "#F0626A")
    elif kind == "javascript":
        art = base("#1A1A12", "#F7DF1E", 0.55, 0.14) + brand_art("javascript", lx, ly, inner, "#F7DF1E")
    elif kind == "php":
        art = base("#141327", "#8B86E8", 0.55, 0.18) + brand_art("php", lx, ly, inner, "#B3ACF7")
    elif kind == "burp":
        k = s / 28
        bolt = (
            f'<path d="M {n(cx + 2.0 * k)} {n(cy - 9.8 * k)} L {n(cx - 7.6 * k)} {n(cy + 1.6 * k)} H {n(cx - 1.2 * k)} '
            f'L {n(cx - 3.2 * k)} {n(cy + 9.8 * k)} L {n(cx + 7.6 * k)} {n(cy - 2.2 * k)} H {n(cx + 1.1 * k)} Z" fill="#FFFFFF"/>'
        )
        art = rect(x, y, s, s, r, fill="#FF6633") + rect(x, y, s, s, r, fill="none", stroke="#FFD0B8", sw=1.0, opacity=0.55) + bolt
    elif kind == "caido":
        k = s / 28
        star = (
            f"M {n(cx)} {n(cy - 8.2 * k)} L {n(cx + 1.9 * k)} {n(cy - 1.9 * k)} L {n(cx + 8.2 * k)} {n(cy)} "
            f"L {n(cx + 1.9 * k)} {n(cy + 1.9 * k)} L {n(cx)} {n(cy + 8.2 * k)} L {n(cx - 1.9 * k)} {n(cy + 1.9 * k)} "
            f"L {n(cx - 8.2 * k)} {n(cy)} L {n(cx - 1.9 * k)} {n(cy - 1.9 * k)} Z"
        )
        art = base("#12131C", "#C4B5FD", 0.55, 0.12) + circle(cx, cy, 9.0 * k, fill="none", stroke=TEXT, sw=1.5 * k) + path(star, fill=TEXT) + circle(cx, cy, 1.4 * k, fill=BG2)
    elif kind == "zap":
        art = base("#0A1A2C", "#2E9BFF", 0.55, 0.2) + brand_art("zap", lx - 0.3, ly - 0.3, inner + 0.6, "#3FA9FF")
    elif kind in ("sqlmap", "nuclei", "nmap", "subfinder", "httpx", "katana", "ffuf", "gobuster"):
        conf = {
            "sqlmap": ("S", "#FF5A6A", "#23111A", None),
            "nuclei": ("N", "#7CC4FF", "#0F2140", None),
            "nmap": ("N", "#39FF88", "#0B241C", "radar"),
            "subfinder": ("S", "#59B8FF", "#0D1E32", None),
            "httpx": ("h", "#7CD8FF", "#0E2434", "bars"),
            "katana": ("K", "#F2EEF8", "#17141F", "slash"),
            "ffuf": ("f", "#E0B0FF", "#1B1230", None),
            "gobuster": ("G", "#39FFD0", "#0A2424", None),
        }[kind]
        ch, col, bgc, deco = conf
        ts = s * 0.52
        tw = text_width(CHAKRA, ch, ts)
        art = base(bgc, col, 0.55, 0.2) + c.text(CHAKRA, x + (s - tw) / 2, y + s * 0.64, ch, ts, col)
        if deco == "radar":
            art += circle(x + s * 0.74, y + s * 0.25, s * 0.065, fill=col)
            art += circle(x + s * 0.74, y + s * 0.25, s * 0.13, fill="none", stroke=col, sw=1, opacity=0.55)
        elif deco == "bars":
            art += path(f"M {n(x + s * 0.69)} {n(y + s * 0.25)} l 2.0 2.0 l -2.0 2.0 M {n(x + s * 0.79)} {n(y + s * 0.25)} l 2.0 2.0 l -2.0 2.0", stroke=col, sw=1.2, opacity=0.85)
        elif deco == "slash":
            art += path(f"M {n(x + s * 0.64)} {n(y + s * 0.21)} L {n(x + s * 0.85)} {n(y + s * 0.21)}", stroke=VIOLET, sw=1.8, opacity=0.95)
    elif kind == "linux":
        k = s / 30
        peng = (
            f'<g transform="translate({n(cx)} {n(cy + 0.6 * k)}) scale({n(k)})">'
            + ellipse(0, 3.2, 8.6, 10.2, fill="#15161F")
            + ellipse(-8.2, 4.6, 3.0, 7.4, fill="#15161F", extra=' transform="rotate(22 -8.2 4.6)"')
            + ellipse(8.2, 4.6, 3.0, 7.4, fill="#15161F", extra=' transform="rotate(-22 8.2 4.6)"')
            + ellipse(0, 4.4, 5.6, 7.6, fill="#F4F1FA")
            + circle(0, -7.4, 5.6, fill="#15161F")
            + ellipse(-2.4, -8.0, 1.5, 1.9, fill="#FFFFFF") + circle(-2.2, -7.8, 0.9, fill="#15161F")
            + ellipse(2.4, -8.0, 1.5, 1.9, fill="#FFFFFF") + circle(2.6, -7.8, 0.9, fill="#15161F")
            + path("M -3.2 -4.4 L 0 -1.8 L 3.2 -4.4 L 1.8 -2.4 L 0 -1.2 L -1.8 -2.4 Z", fill="#FFB020")
            + ellipse(-4.4, 12.2, 4.6, 2.2, fill="#FFB020")
            + ellipse(4.4, 12.2, 4.6, 2.2, fill="#FFB020")
            + "</g>"
        )
        art = base("#101018", "#FCC624", 0.45, 0.1) + peng
    elif kind == "docker":
        art = base("#0C1828", "#2E86D8", 0.55, 0.18) + brand_art("docker", lx, ly, inner, "#3C9BF0")
    elif kind == "git":
        art = base("#201210", "#F0503A", 0.5, 0.16) + brand_art("git", lx, ly, inner, "#F0503A")
    elif kind == "github":
        art = base("#101018", "#A855F7", 0.5, 0.1) + brand_art("github", lx, ly, inner, "#E8E8F0")
    else:
        raise KeyError(kind)
    return art


TECH = [
    ("python", "Python"), ("go", "Go"), ("bash", "Bash"), ("c", "C"), ("javascript", "JavaScript"), ("php", "PHP"),
    ("burp", "Burp Suite"), ("caido", "Caido"), ("zap", "OWASP ZAP"), ("sqlmap", "SQLMap"), ("nuclei", "Nuclei"),
    ("nmap", "Nmap"), ("subfinder", "Subfinder"), ("httpx", "httpx"), ("katana", "Katana"), ("ffuf", "ffuf"),
    ("gobuster", "Gobuster"),
    ("linux", "Linux"), ("docker", "Docker"), ("git", "Git"), ("github", "GitHub"),
]


def build_tech_icons():
    os.makedirs(os.path.join(os.path.dirname(ART), "..", "assets", "tech"), exist_ok=True)
    for slug, name in TECH:
        c = Canvas(28, 28, f"{name} logo")
        c.add(tech_chip(c, slug, 1, 1, 26))
        c.save(f"tech/{slug}.svg")


def build_lang_dots(items):
    # remove stale dots
    tdir = os.path.join(os.path.dirname(ART), "..", "assets", "tech")
    os.makedirs(tdir, exist_ok=True)
    for fn in os.listdir(tdir):
        if fn.startswith("dot-"):
            os.remove(os.path.join(tdir, fn))
    for i, it in enumerate(items):
        color = LANG_COLORS.get(it["name"]) or LANG_FALLBACK[i % len(LANG_FALLBACK)]
        c = Canvas(12, 12, f"{it['name']} color")
        c.add(circle(6, 6, 5.2, fill=color, opacity=0.28))
        c.add(circle(6, 6, 3.5, fill=color))
        slug = it["name"].lower().replace(" ", "-")
        c.save(f"tech/dot-{slug}.svg")


# ===========================================================================
# field notes illustration (vector line-art + sourced swordswoman)
# ===========================================================================
def build_field_notes():
    Wc, Hc = 846, 188
    c = Canvas(
        Wc, Hc,
        "Field notes illustration — neon torii gate and Mount Fuji line-art, the vertical inscription 生きる, and a blindfolded swordswoman holding a crimson neon blade",
    )
    c.d(f'<clipPath id="fnClip"><rect x="0.5" y="0.5" width="{Wc - 1}" height="{Hc - 1}" rx="10"/></clipPath>')
    bg = c.lingrad("fnBg", [(0, "#0C0C18"), (0.5, "#090A11"), (1, BG)], 0, 0, 1, 1)
    c.d('<radialGradient id="fnHazeL" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#A855F7" stop-opacity="0.22"/><stop offset="1" stop-color="#A855F7" stop-opacity="0"/></radialGradient>')
    c.d('<radialGradient id="fnHazeR" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#E040FB" stop-opacity="0.34"/><stop offset="0.55" stop-color="#A855F7" stop-opacity="0.12"/><stop offset="1" stop-color="#E040FB" stop-opacity="0"/></radialGradient>')
    c.d('<radialGradient id="fnVign" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#08090D" stop-opacity="0.88"/><stop offset="0.62" stop-color="#08090D" stop-opacity="0.45"/><stop offset="1" stop-color="#08090D" stop-opacity="0"/></radialGradient>')
    c.d('<linearGradient id="fnFadeB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#08090D" stop-opacity="0"/><stop offset="1" stop-color="#08090D" stop-opacity="0.92"/></linearGradient>')

    out = ['<g clip-path="url(#fnClip)">']
    out.append(rect(0, 0, Wc, Hc, fill=bg))
    # blueprint grid fading in from edges
    grid = []
    for gx in range(24, Wc, 24):
        grid.append(line(gx, 0, gx, Hc, VIOLET, 0.7, 0.05, cap="butt"))
    for gy in range(14, Hc, 24):
        grid.append(line(0, gy, Wc, gy, CYAN, 0.7, 0.04, cap="butt"))
    out.append("".join(grid))
    out.append(ellipse(170, 104, 220, 100, fill="url(#fnHazeL)"))
    out.append(ellipse(744, 96, 180, 130, fill="url(#fnHazeR)"))

    # ---- line-art scene (left) ----
    VP = "#B98CFF"
    scene = []
    # horizon / mist
    scene.append(line(28, 158, 470, 158, VIOLET, 1.0, 0.4, dash="1 4"))
    scene.append(line(40, 166, 250, 166, VIOLET, 0.9, 0.25, dash="1 5"))
    scene.append(line(300, 170, 520, 170, CYAN, 0.9, 0.24, dash="1 5"))
    # big HUD sun ring
    scene.append(circle(408, 56, 30, fill="none", stroke=MAGENTA, sw=1.5, opacity=0.75))
    scene.append(circle(408, 56, 38, fill="none", stroke=MAGENTA, sw=0.9, opacity=0.35, extra=' stroke-dasharray="3 6"'))
    scene.append(circle(408, 56, 22, fill="none", stroke=ORANGE, sw=0.9, opacity=0.45, extra=' stroke-dasharray="14 6"'))
    # torii gate centered at cx=138
    cx = 140
    gate = (
        f"M {cx - 76} 41 C {cx - 52} 36.5 {cx - 26} 34.8 {cx} 34.8 C {cx + 26} 34.8 {cx + 52} 36.5 {cx + 76} 41 "
        f"L {cx + 70} 51.6 C {cx + 46} 47.6 {cx + 23} 46.2 {cx} 46.2 C {cx - 23} 46.2 {cx - 46} 47.6 {cx - 70} 51.6 Z"
    )
    scene.append(path(gate, fill="#0C0A18", stroke=VP, sw=2.0))
    scene.append(path(f"M {cx - 76} 41 C {cx - 52} 36.5 {cx - 26} 34.8 {cx} 34.8", stroke=CYAN, sw=1.1, opacity=0.55))
    scene.append(line(cx - 58, 62.5, cx + 58, 62.5, VP, 2.2))
    scene.append(line(cx - 9, 46.4, cx - 9, 62.5, VP, 1.8))
    scene.append(line(cx + 9, 46.4, cx + 9, 62.5, VP, 1.8))
    scene.append(line(cx - 44, 50.5, cx - 44, 142, VP, 2.6))
    scene.append(line(cx + 44, 50.5, cx + 44, 142, VP, 2.6))
    scene.append(line(cx - 52, 142, cx - 36, 142, VP, 2.4))
    scene.append(line(cx + 36, 142, cx + 52, 142, VP, 2.4))
    scene.append(line(cx - 2.4, 34.8, cx - 2.4, 25.5, VP, 1.7))
    scene.append(line(cx + 2.4, 34.8, cx + 2.4, 25.5, VP, 1.7))
    scene.append(line(cx - 7, 25.5, cx + 7, 25.5, VP, 1.7))
    scene.append(path(f"M {cx} 17 l 3 5 h -6 Z", fill=MAGENTA))
    scene.append(line(cx - 44, 126, cx + 44, 126, VP, 1.2, 0.55))
    # mount fuji
    fuji = "M 252 152 L 292 74 L 300 82 L 310 72 L 320 84 L 330 76 L 372 152 Z"
    scene.append(path(fuji, fill="#0D0B18", stroke=VP, sw=2.0))
    scene.append(path("M 292 74 L 300 82 L 310 72 L 320 84 L 330 76 L 324.5 92 L 316 86 L 307 95 L 298 88 L 290 92 Z", fill="none", stroke=CYAN, sw=1.4, opacity=0.75))
    scene.append(path("M 307 104 C 304 120 302 134 300 148 M 322 106 C 326 122 330 136 334 148", fill="none", stroke=VP, sw=1.1, opacity=0.45))
    # stars / crosses
    for (sx, sy, r_, col) in [(38, 40, 2.4, VP), (222, 32, 2.0, CYAN), (238, 96, 1.8, VP), (64, 118, 1.8, MAGENTA), (356, 26, 2.0, VP), (452, 112, 1.6, CYAN), (206, 128, 1.5, VP)]:
        scene.append(path(f"M {sx - r_} {sy} H {sx + r_} M {sx} {sy - r_} V {sy + r_}", stroke=col, sw=1.0, opacity=0.6))
    out.append(glow(c, "".join(scene), 2.8, 0.55))
    out.append("".join(scene))
    # 生きる inscription
    kj = []
    for ch, ky in zip("生きる", [70, 96, 122]):
        kj.append(c.text(CJK, 480, ky, ch, 19.5, VIOLET_HI, ls=0))
    out.append(glow(c, "".join(kj), 3.2, 0.55))
    out.append("".join(kj))
    # small prompt & HUD marks
    out.append(c.text(STM, 22, 30, ">_", 11.5, GREEN, ls=0.4))
    out.append(c.text(STM, 520, 30, "// FIELD.LOG", 8.4, "#7C86A2", ls=1.6))
    out.append(line(604, 27, 636, 27, VIOLET, 1.0, 0.5, cap="butt"))

    # ---- swordswoman (right) ----
    img_h = 220
    img_w = round(img_h * 394 / 460)
    ix = Wc - img_w - 10
    iy = -14
    halo = c.radgrad("fnCharHalo", [(0, MAGENTA, 0.5), (0.5, VIOLET_DEEP, 0.28), (1, BG, 0)], 0.5, 0.5, 0.5)
    out.append(ellipse(ix + img_w * 0.5, 96, 150, 130, fill=halo))
    arcs = (
        circle(ix + img_w * 0.48, 88, 82, fill="none", stroke=CYAN, sw=1.1, opacity=0.42, extra=' stroke-dasharray="42 16 8 22" transform="rotate(-46 %d 88)"' % int(ix + img_w * 0.48))
        + circle(ix + img_w * 0.48, 88, 96, fill="none", stroke=VIOLET, sw=0.9, opacity=0.32, extra=' stroke-dasharray="3 9"')
        + path(f"M {ix + 12} 36 l -12 -10 M {ix + 8} 54 l -16 -4", stroke=MAGENTA, sw=1.8, opacity=0.8)
    )
    out.append(glow(c, arcs, 2.4, 0.45))
    out.append(arcs)
    # soft vignette so she emerges from the line-art night (no hard vertical seam)
    out.append(ellipse(ix + img_w * 0.5 + 12, 98, 190, 132, fill="url(#fnVign)"))
    uri = data_uri("samurai.webp", "image/webp")
    out.append(f'<image href="{uri}" x="{ix}" y="{iy}" width="{img_w}" height="{img_h}" preserveAspectRatio="xMidYMid meet"/>')
    out.append(rect(560, 124, 286, 64, fill="url(#fnFadeB)"))

    # scanlines + frame
    c.d('<pattern id="fnScan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#A855F7" opacity="0.05"/></pattern>')
    out.append(rect(0, 0, Wc, Hc, fill="url(#fnScan)"))
    out.append(rect(0.5, 0.5, Wc - 1, Hc - 1, 10, fill="none", stroke=VIOLET, sw=1.0, opacity=0.34))
    # HUD corner brackets
    br = (
        path("M 12 36 V 18 Q 12 12 18 12 H 40", stroke=CYAN, sw=1.8, opacity=0.85, join="round")
        + path("M 834 150 V 170 Q 834 176 828 176 H 802", stroke=MAGENTA, sw=1.8, opacity=0.8, join="round")
        + rect(10.4, 10.4, 4, 4, 1, fill=MAGENTA, opacity=0.9)
    )
    out.append(glow(c, br, 2.4, 0.45))
    out.append(br)
    out.append("</g>")
    c.add(*out)
    c.save("field-notes.svg")


# ===========================================================================
# telemetry charts (no text — numbers & labels are real text in README)
# ===========================================================================
def chart_colors(items):
    colors = []
    for i, it in enumerate(items):
        colors.append(LANG_COLORS.get(it["name"]) or LANG_FALLBACK[i % len(LANG_FALLBACK)])
    return colors


def build_telemetry(data: dict):
    Wc, Hc = 846, 164
    act, langs = data["activity"], data["languages"]
    c = Canvas(
        Wc, Hc,
        "Telemetry charts: 53-week contribution sparkline and language share donut",
    )
    # two panels: left 0..500, right 516..846
    def panel(x, w, color):
        gid = c.lingrad(c.new_id("tp"), [(0, color, 0.14), (0.55, color, 0.03), (1, color, 0.0)], 0, 0, 1, 1)
        parts = [
            rect(x, 0.5, w, Hc - 1, 10, fill=PANEL),
            rect(x, 0.5, w, Hc - 1, 10, fill=gid),
            rect(x, 0.5, w, Hc - 1, 10, fill="none", stroke=color, sw=1.0, opacity=0.5),
            rect(x + 14, 1.2, w - 28, 0.9, 0.45, fill="#FFFFFF", opacity=0.12),
        ]
        return "".join(parts)

    c.add(panel(0, 500, VIOLET))
    c.add(panel(516, 330, CYAN))

    # ---------- left: activity sparkline ----------
    weeks = act["weeks"][-53:]
    mx = max(weeks) or 1
    bx0, bx1 = 22, 480
    base_y, max_h = 134.0, 84.0
    pitch = (bx1 - bx0) / 53
    bw = pitch * 0.64
    # grid
    for gy, op in [(50, 0.3), (78, 0.22), (106, 0.16), (base_y, 0.5)]:
        c.add(line(bx0 - 4, gy, bx1 + 4, gy, MUTED, 0.9, op, cap="butt", dash="1 4"))
    c.add(line(bx0 - 4, base_y, bx1 + 4, base_y, VIOLET, 1.1, 0.65, cap="butt"))
    c.d('<linearGradient id="actBar" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#6D28D9"/><stop offset="0.62" stop-color="#A855F7"/><stop offset="1" stop-color="#D4B0FF"/></linearGradient>')
    bars = []
    for i, val in enumerate(weeks):
        if val <= 0:
            # tiny baseline tick keeps the weekly rhythm visible
            bars.append(rect(bx0 + i * pitch + pitch * 0.18, base_y - 1.6, bw, 1.6, 0.6, fill=VIOLET_DEEP, opacity=0.5))
            continue
        h = max(2.4, (val / mx) ** 0.62 * max_h)
        x = bx0 + i * pitch + (pitch - bw) / 2
        col = "url(#actBar)"
        if val == mx:
            col = MAGENTA
        elif i == len(weeks) - 1:
            col = GREEN
        bars.append(rect(x, base_y - h, bw, h, 1.0, fill=col))
    c.add("".join(bars))
    # taller bar glow + peak / latest markers
    peak_i = weeks.index(mx)
    px = bx0 + peak_i * pitch + pitch / 2
    c.add(path(f"M {n(px)} {n(base_y - max_h - 10)} l 3.4 3.4 -3.4 3.4 -3.4 -3.4 Z", fill=MAGENTA))
    lx = bx0 + (len(weeks) - 1) * pitch + pitch / 2
    c.add(circle(lx, base_y + 9, 2.3, fill=GREEN))
    # HUD corner ticks of the panel
    c.add(path("M 10 22 V 12 H 20 M 480 152 H 490 V 142", stroke=VIOLET, sw=1.1, opacity=0.55))
    c.add(path("M 14 14 h 6 M 484 150 h -6", stroke=CYAN, sw=1.4, opacity=0.6))

    # ---------- right: language donut ----------
    items = langs["items"]
    total = langs["total_bytes"]
    cols = chart_colors(items)
    cx, cy, r, sw = 590, 86, 40, 15
    circ = 2 * math.pi * r
    off = 0.0
    c.add(circle(cx, cy, r, fill="none", stroke="#1A1C2A", sw=sw))
    for it, col in zip(items, cols):
        frac = it["bytes"] / total
        seg = frac * circ
        gap = min(2.2, max(1.0, seg * 0.2))
        dash = max(0.4, seg - gap)
        c.add(circle(cx, cy, r, fill="none", stroke=col, sw=sw, extra=f' stroke-dasharray="{n(dash)} {n(circ - dash)}" stroke-dashoffset="{n(-off)}" transform="rotate(-90 {cx} {cy})"'))
        off += seg
    # HUD rings and center mark
    c.add(circle(cx, cy, r + 13, fill="none", stroke=CYAN, sw=0.9, opacity=0.4, extra=' stroke-dasharray="2 6"'))
    c.add(circle(cx, cy, r + 19, fill="none", stroke=VIOLET, sw=1.0, opacity=0.35, extra=' stroke-dasharray="30 12 6 12"'))
    c.add(circle(cx, cy, 18, fill="none", stroke=VIOLET, sw=1.0, opacity=0.55))
    c.add(circle(cx, cy, 3.2, fill=VIOLET))
    c.add(circle(cx, cy, 7.5, fill="none", stroke=MAGENTA, sw=1.1, opacity=0.7))
    # bar ticks column (visual rhythm, mirrors legend rows)
    for i in range(len(items)):
        yy = 38 + i * 15.5
        c.add(rect(666, yy - 2.2, 10 + (i * 5) % 14, 4.4, 1.6, fill=cols[i], opacity=0.8))
    c.add(path("M 824 146 H 836 V 134", stroke=CYAN, sw=1.1, opacity=0.5))
    c.add(path("M 522 14 h 6 M 520 22 V 12 H 530", stroke=VIOLET, sw=1.1, opacity=0.5))
    c.save("telemetry.svg")


# ===========================================================================
# footer ornament
# ===========================================================================
def build_footer_ornament():
    Wc, Hc = 846, 40
    c = Canvas(Wc, Hc, "Neon footer ornament")
    cy = 20
    gl = c.lingrad("foL", [(0, VIOLET, 0.0), (0.4, VIOLET, 0.85), (0.8, MAGENTA, 0.8), (1, MAGENTA, 0.0)], 0, 0, 1, 0)
    gr = c.lingrad("foR", [(0, CYAN, 0.0), (0.4, CYAN, 0.8), (0.8, VIOLET, 0.8), (1, VIOLET, 0.0)], 0, 0, 1, 0)
    lineL = path(f"M 120 {cy} H 378 l 6 2.6 H 398", stroke=gl, sw=1.4, join="miter", cap="butt")
    lineR = path(f"M 448 22.6 H 462 l 6 -2.6 H 726", stroke=gr, sw=1.4, join="miter", cap="butt")
    c.add(glow(c, lineL + lineR, 2.4, 0.5))
    # central emblem
    em = (
        path(f"M 423 8 l 7.4 12 -7.4 12 -7.4 -12 Z", fill="none", stroke=VIOLET, sw=1.6)
        + path(f"M 423 13.5 l 3.6 6.5 -3.6 6.5 -3.6 -6.5 Z", fill=MAGENTA)
        + circle(423, cy, 15.5, fill="none", stroke=CYAN, sw=0.9, opacity=0.5, extra=' stroke-dasharray="2 4"')
        + path("M 398 20 h 8 M 440 20 h 8", stroke=CYAN, sw=1.3, opacity=0.8)
    )
    c.add(glow(c, em, 2.8, 0.55))
    # hatches
    h = []
    for side in (0, 1):
        for i in range(4):
            x0 = 16 + i * 15 if side == 0 else Wc - 16 - 12 - i * 15
            col = (VIOLET, VIOLET, MAGENTA, VIOLET)[i] if side == 0 else (VIOLET, CYAN, VIOLET, MAGENTA)[i]
            h.append(path(f"M {x0} 27 L {x0 + 6} 13 H {x0 + 12} L {x0 + 6} 27 Z", fill=col, opacity=0.9))
    c.add(glow(c, "".join(h), 2.8, 0.45))
    c.add(circle(104, cy, 2.0, fill=VIOLET) + circle(742, cy, 2.0, fill=CYAN))
    c.save("footer-ornament.svg")
