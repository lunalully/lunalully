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

def data_uri(relpath: str, mime: str) -> str:
    p = os.path.join(ART, relpath)
    with open(p, "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode("ascii")


def logo_image(key: str, box: float, cx: float, cy: float) -> str:
    """Embed a 96px transparent official logo PNG centred at (cx, cy)."""
    uri = data_uri(f"logos/{key}.png", "image/png")
    return f'<image href="{uri}" x="{n(cx - box / 2)}" y="{n(cy - box / 2)}" width="{n(box)}" height="{n(box)}" preserveAspectRatio="xMidYMid meet"/>' 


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
        art = base("#0D2216", "#4EAA25", 0.55, 0.2) + brand_art("gnubash", lx - 0.3, ly - 0.3, inner + 0.6, "#4EAA25")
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
        art = base("#101018", "#C4B5FD", 0.6, 0.14) + logo_image("caido", 20.5, cx, cy)
    elif kind == "zap":
        art = base("#0A1A2C", "#2E9BFF", 0.55, 0.2) + brand_art("zap", lx - 0.3, ly - 0.3, inner + 0.6, "#3FA9FF")
    elif kind in ("nuclei", "subfinder", "httpx", "katana", "ffuf", "sqlmap", "nmap", "gobuster"):
        conf = {
            "nuclei": ("#130F24", VIOLET, 0.62, 0.2, 20.5),
            "subfinder": ("#0C1B2A", CYAN, 0.55, 0.18, 20.5),
            "httpx": ("#0C1D2A", CYAN, 0.55, 0.18, 19.5),
            "katana": ("#161029", VIOLET, 0.62, 0.2, 21.5),
            "ffuf": ("#0C1E28", CYAN, 0.55, 0.16, 21.0),
            "sqlmap": ("#22140E", ORANGE, 0.55, 0.16, 20.5),
            "nmap": ("#0C1C28", CYAN, 0.55, 0.18, 21.5),
            "gobuster": ("#0C1B2A", CYAN, 0.55, 0.18, 21.0),
        }[kind]
        bgc, col, sop, tone, box = conf
        art = base(bgc, col, sop, tone) + logo_image(kind, box, cx, cy)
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


def build_dots():
    """Small coloured status dots used in the focus chips under the hero."""
    dots = {"violet": VIOLET, "green": GREEN, "orange": ORANGE, "magenta": MAGENTA}
    for name, color in dots.items():
        c = Canvas(12, 12, f"{name} dot")
        c.add(circle(6, 6, 5.2, fill=color, opacity=0.28))
        c.add(circle(6, 6, 3.5, fill=color))
        c.save(f"dot-{name}.svg")


# ===========================================================================
# field notes illustration (vector line-art + sourced swordswoman)
# ===========================================================================
def build_field_notes():
    Wc, Hc = 846, 188
    c = Canvas(
        Wc, Hc,
        "Field notes — neon night street with shrine lanterns and a café sign, with a blindfolded swordswoman holding a crimson neon blade",
    )
    c.d(f'<clipPath id="fnClip"><rect x="0.5" y="0.5" width="{Wc - 1}" height="{Hc - 1}" rx="10"/></clipPath>')
    uri = data_uri("field-art.webp", "image/webp")
    out = ['<g clip-path="url(#fnClip)">']
    out.append(f'<image href="{uri}" x="0" y="0" width="{Wc}" height="{Hc}" preserveAspectRatio="xMidYMid slice"/>')
    # ultra-subtle scanlines to tie the raster into the interface
    c.d('<pattern id="fnScan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#A855F7" opacity="0.055"/></pattern>')
    out.append(rect(0, 0, Wc, Hc, fill="url(#fnScan)"))
    # bottom HUD strip tick ruler
    ticks = []
    for i, tx in enumerate(range(560, 800, 16)):
        ticks.append(rect(tx, 177, 1.2, 3.4 if i % 4 else 5.4, 0.6, fill=CYAN if i % 4 == 0 else VIOLET, opacity=0.55))
    out.append("".join(ticks))
    # frame + corner brackets + labels
    out.append(rect(0.5, 0.5, Wc - 1, Hc - 1, 10, fill="none", stroke=VIOLET, sw=2.0, opacity=0.28, extra=f' filter="url(#{c.ensure_blur(3)})"'))
    out.append(rect(0.5, 0.5, Wc - 1, Hc - 1, 10, fill="none", stroke=VIOLET, sw=1.0, opacity=0.42))
    br = (
        path("M 12 36 V 18 Q 12 12 18 12 H 40", stroke=CYAN, sw=1.9, opacity=0.9, join="round")
        + path("M 834 150 V 170 Q 834 176 828 176 H 802", stroke=MAGENTA, sw=1.9, opacity=0.85, join="round")
        + rect(10.4, 10.4, 4, 4, 1, fill=MAGENTA, opacity=0.95)
    )
    out.append(glow(c, br, 2.4, 0.45))
    out.append(br)
    hud = c.text(STM, 22, 30, ">_", 11.5, GREEN, ls=0.4)
    hud += c.text(STM, 520, 30, "// FIELD.LOG", 8.6, "#B4BDD4", ls=1.7)
    hud += line(604, 27, 638, 27, CYAN, 1.1, 0.7, cap="butt")
    hud += circle(646, 27, 2.0, fill=MAGENTA, opacity=0.9)
    out.append(hud)
    out.append("</g>")
    c.add(*out)
    c.save("field-notes.svg")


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
