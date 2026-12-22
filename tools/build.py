#!/usr/bin/env python3
"""build.py - generates every SVG asset in assets/ and README.md.

Run:  python3 tools/build.py
Content lives in this file so the whole profile is reproducible.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import svgkit as K
from brand_icons import ICONS
from svgkit import (
    ASSETS, BG, BG_CARD, CHAKRA, CHAKRA_S, CJK, DIM, FONTS, GOLDMAN, GREEN, JBM, JBM_B,
    JBM_M, LINE, MUTED, ORANGE, ORANGE_DIM, PURPLE, PURPLE_DARK, PURPLE_DEEP, PURPLE_HI,
    ROOT, STM, TEXT, W, Canvas, brand, card, circle, ellipse, g, glow, icon, line, n,
    path, rect, section_header, text_width, tile,
)
from svgkit import (
    ICON_ARROW, ICON_BARS, ICON_CHECK_CIRCLE, ICON_CODE, ICON_DOC, ICON_FLASK, ICON_GEAR,
    ICON_GLOBE, ICON_LINK, ICON_LINKEDIN, ICON_LOCK, ICON_NINJA, ICON_SHIELD,
    ICON_SHIELD_FILLED, ICON_TARGET, ICON_TERMINAL, ICON_WRENCH,
)

DATA = json.load(open(os.path.join(ROOT, "data", "telemetry.json"), encoding="utf-8"))

GITHUB_PROFILE = "https://github.com/lunalully"
GITHUB_REPOS = "https://github.com/lunalully?tab=repositories"
URL_LINKEDIN = "https://www.linkedin.com/in/luna-ferreira-reges/"
URL_PORTFOLIO = "https://lunalully.github.io/Cybersecurity-Portifolio/"
URL_LUNATIC = "https://github.com/lunalully/lunatic"
URL_KOFFUSTER = "https://github.com/lunalully/koffuster"
URL_REPOS = GITHUB_REPOS


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def rich_line(c: Canvas, x: float, y: float, spans, font, size: float, ls: float = 0.0, fallback=()):
    """Draw a line made of (text, fill) spans; returns (svg, width)."""
    parts = []
    cx = x
    for text, fill in spans:
        parts.append(c.text(font, cx, y, text, size, fill, ls=ls, fallback=fallback))
        cx += text_width(font, text, size, ls, fallback)
    return "".join(parts), cx - x


def rich_width(spans, font, size, ls=0.0, fallback=()):
    return sum(text_width(font, t, size, ls, fallback) for t, _ in spans)


# ===========================================================================
# Shared hero-ish decorations
# ===========================================================================
def bgfill(c: Canvas, color=BG):
    """Solid canvas backdrop so the design stays legible on GitHub light theme too."""
    c.add(rect(0, 0, c.w, c.h, fill=color))


def chevron_rule(c: Canvas, x1, x2, y, color=PURPLE, op=0.55, sw=1.2):
    mid = x1 + (x2 - x1) * 0.62
    return path(
        f"M {n(x1)} {n(y)} H {n(mid)} l 5 2.2 H {n(x2)}", stroke=color, sw=sw, opacity=op, join="miter", cap="butt"
    )


def tick_row(x, y, color=PURPLE, op=0.7):
    return rect(x, y, 2.2, 6, 1, fill=color, opacity=op)


# ===========================================================================
# nav.svg - four neon focus chips
# ===========================================================================
def build_nav():
    Wc, Hc = 846, 40
    c = Canvas(Wc, Hc, "Focus: web security, API security, AppSec, vulnerability research")
    bgfill(c)
    chips = [
        ("shield", "WEB SECURITY", PURPLE),
        ("code", "API SECURITY", GREEN),
        ("lock", "APPSEC", ORANGE),
        ("flask", "VULNERABILITY RESEARCH", PURPLE),
    ]
    icons = {"shield": ICON_SHIELD, "code": ICON_CODE, "lock": ICON_LOCK, "flask": ICON_FLASK}
    size, ls, cy, h = 13.4, 1.1, 20.0, 34.0
    items = []
    for kind, label, color in chips:
        tw = text_width(STM, label, size, ls)
        items.append([kind, label, color, 10 + 24 + 9 + tw + 14])
    zone = (Wc - 20 - sum(it[3] for it in items)) / 3.0
    x = 10.0
    for i, (kind, label, color, w) in enumerate(items):
        y = cy - h / 2
        gid = c.lingrad(c.new_id("chip"), [(0, color, 0.22), (0.5, color, 0.05), (1, color, 0.0)], 0, 0, 1, 0)
        c.add(rect(x, y, w, h, h / 2, fill="#0B0C12"))
        c.add(rect(x, y, w, h, h / 2, fill=gid))
        c.add(rect(x, y, w, h, h / 2, fill="none", stroke=color, sw=2.0, opacity=0.38,
                   extra=f' filter="url(#{c.ensure_blur(2.6)})"'))
        c.add(rect(x, y, w, h, h / 2, fill="none", stroke=color, sw=1.25, opacity=0.62))
        # icon disc
        icx, icy = x + 22, cy
        c.add(circle(icx, icy, 12.4, fill="#0E0F17", stroke=color, sw=1.5, opacity=0.95))
        c.add(circle(icx, icy, 12.4, fill="none", stroke=color, sw=2.2, opacity=0.3,
                     extra=f' filter="url(#{c.ensure_blur(2)})"'))
        isz = 13.0 if kind != "flask" else 13.5
        art = f'<g color="{color}">{icon(icons[kind], icx - isz / 2, icy - isz / 2, isz)}</g>'
        c.add(glow(c, art, 1.8, 0.45))
        # label
        c.add(glow(c, c.text(STM, x + 43, cy + 4.7, label, size, color, ls=ls), 2.2, 0.42))
        x += w
        if i < len(items) - 1:
            sx = x + zone / 2
            ln = line(sx, cy - 12, sx, cy + 12, PURPLE, 1.2, 0.55)
            c.add(glow(c, ln, 2.2, 0.5))
            c.add(circle(sx, cy - 16.5, 1.4, fill=PURPLE, opacity=0.65))
            c.add(circle(sx, cy + 16.5, 1.4, fill=PURPLE, opacity=0.65))
            x += zone
    c.add(rect(10, 38.6, 2.4, 1, fill=ORANGE, opacity=0.85))
    c.add(rect(833.6, 38.6, 2.4, 1, fill=GREEN, opacity=0.7))
    c.save("nav.svg")


# ===========================================================================
# divider.svg
# ===========================================================================
def build_divider():
    Wc, Hc = 846, 22
    c = Canvas(Wc, Hc, "Neon divider")
    bgfill(c)
    # main purple rail with a kink
    rail = (
        path("M 16 11.4 H 556 l 7 3.0 H 830", stroke=PURPLE, sw=1.5, opacity=0.72, join="miter", cap="butt")
        + path("M 300 14.6 H 548", stroke=PURPLE, sw=1.0, opacity=0.28, join="miter", cap="butt")
    )
    c.add(glow(c, rail, 2.4, 0.45))
    orb = (
        path("M 16 6.2 H 146 L 154 9.2 H 16 Z", fill=ORANGE, opacity=0.95)
        + path("M 162 7.6 H 170 L 168 9.0 H 160 Z", fill=ORANGE, opacity=0.8)
        + path("M 178 7.6 H 182 L 180.2 9.0 H 176 Z", fill=ORANGE, opacity=0.55)
    )
    c.add(glow(c, orb, 2.2, 0.5))
    orb2 = (
        path("M 690 6.2 H 770 L 760 10.6 H 680 Z", fill=ORANGE, opacity=0.95)
        + path("M 778 7.4 H 806 L 800 10.0 H 772 Z", fill=ORANGE, opacity=0.85)
        + path("M 813 7.9 H 830 L 827 9.7 H 810 Z", fill=ORANGE, opacity=0.7)
        + path("M 640 7.2 H 662 L 658 9.2 H 636 Z", fill=PURPLE, opacity=0.75)
    )
    c.add(glow(c, orb2, 2.2, 0.48))
    c.add(rect(16, 15.8, 40, 1.0, 1, fill=PURPLE, opacity=0.28))
    c.add(rect(790, 14.8, 40, 1.0, 1, fill=PURPLE, opacity=0.28))
    c.save("divider.svg")


# ===========================================================================
# marker.svg
# ===========================================================================
def build_marker():
    c = Canvas(28, 28, "Section marker")
    art = f'<g color="{PURPLE}">{icon(ICON_TARGET, 2, 2, 24)}</g>'
    c.add(glow(c, art, 2.6, 0.65))
    c.save("marker.svg")


# ===========================================================================
# section headers
# ===========================================================================
def build_headers():
    specs = [
        ("01", "PROFILE", "target", "header-01.svg", 846, 16, 830),
        ("02", "SECURITY DISCIPLINES", "target", "header-02.svg", 846, 16, 830),
        ("03", "TECHNICAL ENVIRONMENT", "target", "header-03.svg", 846, 16, 830),
        ("06", "TELEMETRY", "bars", "header-06.svg", 518, 16, 500),
        ("07", "UPLINK", "link", "header-07.svg", 328, 6, 312),
    ]
    for num, title, kind, fname, w, x, x_end in specs:
        c = Canvas(w, 30, f"{num} // {title}")
        bgfill(c)
        c.add(header_at(c, num, title, x, 4, x_end, kind))
        c.save(fname)


def header_at(c: Canvas, num, title, x, y, x_end, kind="target", icon_color=PURPLE, size=20.0):
    """Header with configurable icon colour (04 uses a green terminal glyph)."""
    icon_art = {"target": ICON_TARGET, "bars": ICON_BARS, "link": ICON_LINK, "terminal": ICON_TERMINAL, "doc": ICON_DOC}[kind]
    if kind == "bars":
        ic = icon(icon_art, x - 2, y + 1.5, 24, view=26)
    elif kind == "terminal":
        ic = icon(icon_art, x, y + 2.0, 23)
    else:
        ic = icon(icon_art, x, y + 1.5, 24)
    ic = f'<g color="{icon_color}">{ic}</g>'
    parts = [glow(c, ic, 2.4, 0.55)]
    label = f"{num} // {title}"
    tx = x + 40
    ty = y + 21.0
    t = c.text(STM, tx, ty, label, size, PURPLE, ls=1.9)
    parts.append(glow(c, t, 2.4, 0.5))
    tw = text_width(STM, label, size, 1.9)
    lx = tx + tw + 14
    if lx < x_end - 50:
        line_svg = chevron_rule(c, lx, x_end, y + 18.0)
        parts.append(glow(c, line_svg, 2.0, 0.36))
        parts.append(line_svg)
        parts.append(path(f"M {n(x_end - 5)} {n(y + 20.2)} h 5", stroke=PURPLE, sw=1.5, opacity=0.8))
    return "".join(parts)


# ===========================================================================
# 01 // PROFILE
# ===========================================================================
PROFILE_LINES = [
    [("I work with ", None), ("offensive security", "green"), (", focusing on ", None), ("web application", "green")],
    [("penetration testing", "green"), (" and ", None), ("API security assessments", "green"), (".", None)],
    [("My work covers ", None), ("authentication and authorization testing", "green"), (", attack", None)],
    [("surface analysis", "green"), (" and ", None), ("vulnerability research", "green"), (".", None)],
    [("I build ", None), ("custom tools", "green"), (", automate workflows and study how software breaks.", None)],
]
PROFILE_MOTTO = "Less assumptions. More requests. More evidence."


def build_profile():
    size, ls, lh = 13.2, 0.05, 19.8
    maxw = 596
    y0 = 13.0
    para_breaks = {2, 4}  # extra gap before these line indices
    # measure total height first
    y = y0
    for i, spans in enumerate(PROFILE_LINES):
        if i in para_breaks:
            y += 4.0
        w = rich_width([(t, c_) for t, c_ in spans], JBM, size, ls)
        assert w <= maxw + 1, (i, round(w, 1), "".join(t for t, _ in spans))
        y += lh
    y += 4.5
    Hc = int(round(y + 8))
    c = Canvas(630, Hc, "01 // Profile — about Luna Ferreira Reges")
    bgfill(c)
    y = y0
    for i, spans in enumerate(PROFILE_LINES):
        if i in para_breaks:
            y += 4.0
        line_spans = [(t, {"green": GREEN, None: TEXT}[k]) for t, k in spans]
        svg, w = rich_line(c, 16, y, line_spans, JBM, size, ls)
        c.add(svg)
        y += lh
    y += 4.5
    motto = c.text(JBM_M, 16, y, PROFILE_MOTTO, size, PURPLE, ls=0.25)
    c.add(glow(c, motto, 3.2, 0.38))
    c.save("profile-text.svg")

    # --- terminal card ------------------------------------------------------
    tc = Canvas(216, Hc, "Terminal card: OS Linux, Red Team mindset, Web & API focus, status online")
    bgfill(tc)
    cx, cy, cw, ch = 8, 0, 192, 118
    tc.add(card(tc, cx, cy, cw, ch, PURPLE, r=11, tone=0.12, border=0.6, glow_op=0.4))
    rows = ["> OS: Linux", "> Mindset: Red Team", "> Focus: Web & API", "> Status: Online"]
    ts, tls = 12.4, 0.35
    for i, r in enumerate(rows):
        ty = cy + 26 + i * 21.8
        tc.add(glow(tc, tc.text(STM, cx + 13, ty, r, ts, GREEN, ls=tls), 2.0, 0.35))
    last = rows[-1]
    tw = text_width(STM, last, ts, tls)
    cur = rect(cx + 13 + tw + 5, cy + 26 + 3 * 21.8 - 11.0, 8.0, 13.0, 1.6, fill=GREEN)
    tc.add(glow(tc, cur, 3.0, 0.8))
    # tiny corner accents
    tc.add(path(f"M {cx + cw - 24} {cy + 11} h 12", stroke=PURPLE, sw=1.5, opacity=0.7))
    tc.add(circle(cx + cw - 8, cy + 11, 1.6, fill=PURPLE, opacity=0.8))
    tc.save("terminal.svg")


def c_text(c, x, y, s, size, fill, ls=0.0):
    return c.text(JBM, x, y, s, size, fill, ls=ls)


# ===========================================================================
# 02 // SECURITY DISCIPLINES
# ===========================================================================
DISCIPLINES = [
    dict(key="web", title="WEB APPLICATION SECURITY", color=PURPLE, box="left", icon="globe",
         bullets=["Authentication & Session Management", "Authorization & Access Control", "IDOR / BOLA",
                  "Business Logic Vulnerabilities", "Injection Attacks", "Client-Side Security"]),
    dict(key="api", title="API SECURITY", color=GREEN, box="right", icon="gear",
         bullets=["REST API Security", "Endpoint Discovery", "Authentication Testing", "Authorization Testing",
                  "API Attack Surface Analysis"]),
    dict(key="appsec", title="APPLICATION SECURITY", color=ORANGE, box="left", icon="shield",
         bullets=["Vulnerability Assessment", "Security Testing", "Security Misconfigurations", "JavaScript Analysis",
                  "HTTP Protocol Analysis"]),
    dict(key="offsec", title="OFFENSIVE RESEARCH", color=PURPLE, box="right", icon="ninja",
         bullets=["Reconnaissance", "Exploitation Research", "Custom Tooling", "Red Team Operations", "Malware Research"]),
]


def build_disciplines():
    for d in DISCIPLINES:
        color = d["color"]
        c = Canvas(423, 158, d["title"].title() + " — capabilities")
        bgfill(c)
        vx = 16 if d["box"] == "left" else 6
        vy, vw, vh = 2, 401, 150
        c.d(f'<clipPath id="dcClip"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="10"/></clipPath>')
        c.add(card(c, vx, vy, vw, vh, color, r=10, tone=0.21, border=0.64, glow_op=0.44))
        # header icon
        icons = {"globe": ICON_GLOBE, "gear": ICON_GEAR, "shield": ICON_SHIELD_FILLED, "ninja": ICON_NINJA}
        ic_art = f'<g color="{color}">{icon(icons[d["icon"]], vx + 14, vy + 11, 24)}</g>'
        c.add(glow(c, ic_art, 2.2, 0.5))
        # title
        c.add(glow(c, c.text(CHAKRA, vx + 48, vy + 28, d["title"], 17.4, color, ls=0.45), 2.6, 0.4))
        # bullets
        bs, blh = 13.0, 17.25
        maxw = 0
        for i, b in enumerate(d["bullets"]):
            by = vy + 51 + i * blh
            dash = path(f"M {vx + 31} {by - 4.2} h 6.2", stroke=color, sw=1.7, opacity=0.95)
            c.add(dash)
            c.add(c.text(JBM, vx + 46, by, b, bs, TEXT, ls=0.05))
            maxw = max(maxw, text_width(JBM, b, bs, 0.05))
        assert vx + 46 + maxw <= vx + 322, (d["title"], maxw)
        # right-hand illustration
        ix = vx + 310
        if d["key"] == "web":
            art = (
                rect(ix + 14, vy + 46, 68, 58, 7, fill="none", stroke=color, sw=2.2)
                + line(ix + 14, vy + 60, ix + 82, vy + 60, color, 2.2)
                + circle(ix + 23, vy + 53.2, 1.8, fill=color) + circle(ix + 29, vy + 53.2, 1.8, fill=color)
                + circle(ix + 35, vy + 53.2, 1.8, fill=color)
                + circle(ix + 48, vy + 84, 17, fill="none", stroke=color, sw=2.3)
                + ellipse(ix + 48, vy + 84, 7.6, 17, fill="none", stroke=color, sw=2.0)
                + line(ix + 31, vy + 84, ix + 65, vy + 84, color, 2.0)
                + path(f"M {ix + 35} {vy + 74} Q {ix + 48} {vy + 79} {ix + 61} {vy + 74}", stroke=color, sw=1.8)
                + path(f"M {ix + 35} {vy + 94} Q {ix + 48} {vy + 89} {ix + 61} {vy + 94}", stroke=color, sw=1.8)
            )
            c.add(glow(c, art, 2.8, 0.42))
        elif d["key"] == "api":
            bx = vx + 318
            byy = vy + 102
            art = (
                c.text(STM, bx, byy, "{", 70, color)
                + c.text(STM, bx + 44, byy, "}", 70, color)
            )
            c.add(glow(c, art, 3.4, 0.55))
        elif d["key"] == "appsec":
            # bolder shield: redraw with thicker stroke through a scale wrapper
            art = (
                f'<g transform="translate({vx + 314} {vy + 39}) scale({84 / 24})" fill="none" stroke="{color}" '
                f'stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round">'
                '<path d="M12 1.8 20.4 5v6.2c0 5.3-3.4 9.2-8.4 11.1C7 20.4 3.6 16.5 3.6 11.2V5L12 1.8z"/>'
                '<path d="M8.1 11.9l2.7 2.7 5.2-5.5"/></g>'
            )
            c.add(glow(c, art, 3.0, 0.42))
        else:
            # hooded figure, clipped by the rounded card
            fig = (
                '<linearGradient id="hoodG" x1="0" y1="0" x2="0.4" y2="1">'
                '<stop offset="0" stop-color="#4B2A8C"/><stop offset="0.45" stop-color="#241543"/>'
                '<stop offset="1" stop-color="#0D0919"/></linearGradient>'
                f'<g transform="translate({vx + 302} {vy + 40})">'
                f'<path d="M 0 111 C 4 90 16 77 32 70 L 39 55 C 40 32 52 12 70 8 C 88 4 99 20 99 44 L 94 62 '
                f'C 108 70 118 88 122 111 Z" fill="url(#hoodG)" stroke="#7C52DC" stroke-width="1.3"/>'
                f'<path d="M 46 66 C 50 44 62 26 78 22 C 90 20 96 32 95 48 C 93 60 86 68 78 72 C 68 78 56 78 46 66 Z" '
                f'fill="#07050E"/>'
                f'<path d="M 60 84 C 64 94 70 100 78 102 M 44 92 C 48 102 54 108 62 111" fill="none" stroke="#8E66E8" '
                f'stroke-width="1.2" opacity="0.55"/>'
                f'<path d="M 42 57 C 43 34 54 15 70 10 C 84 6 94 15 98 30" fill="none" stroke="#D2B4FF" '
                f'stroke-width="1.4" opacity="0.75"/>'
                f'<path d="M 33 70 C 20 78 10 90 6 104" fill="none" stroke="#A47CF2" stroke-width="1.2" opacity="0.5"/>'
                f'<ellipse cx="67" cy="52" rx="4.2" ry="1.8" fill="#B78AFF" opacity="0.85" transform="rotate(-8 67 52)"/>'
                f'<ellipse cx="82" cy="50" rx="4.0" ry="1.8" fill="#B78AFF" opacity="0.8" transform="rotate(-8 82 50)"/>'
                "</g>"
            )
            c.add(f'<g clip-path="url(#dcClip)">{fig}</g>')
        c.save(f'card-{d["key"]}.svg')


# ===========================================================================
# 03 // TECHNICAL ENVIRONMENT
# ===========================================================================
def tile_logo(c: Canvas, kind: str, x: float, y: float, s: float, gid_n: int = 0):
    """Rounded tile with a recognizable logo, (x,y) top-left, s = tile size."""
    pad = s * 0.115
    inner = s - 2 * pad
    lx, ly = x + pad, y + pad
    r = s * 0.24

    def base(fill="#12131C", stroke="#FFFFFF", sop=0.09):
        return rect(x, y, s, s, r, fill=fill) + rect(x, y, s, s, r, fill="none", stroke=stroke, sw=1, opacity=sop)

    if kind == "python":
        yellow = brand("python", lx, ly, inner, "#FFD83D")
        blue = brand("python", lx, ly, inner, "#4B8BBE")
        cid = c.new_id("pyc")
        c.d(f'<clipPath id="{cid}"><path d="M {n(lx)} {n(ly)} H {n(lx + inner)} L {n(lx)} {n(ly + inner)} Z"/></clipPath>')
        art = base("#0F2237", "#3776AB", 0.5) + yellow + f'<g clip-path="url(#{cid})">{blue}</g>'
    elif kind == "go":
        art = base("#0C1D2C", "#00ADD8", 0.4) + brand("go", lx, ly, inner, "#47BDF2")
    elif kind == "bash":
        ts = s * 0.52
        w1 = text_width(STM, ">", ts)
        w2 = text_width(STM, "_", ts)
        tx = x + (s - (w1 + w2 + 0.6)) / 2
        art = base("#101218") + c.text(STM, tx, y + s * 0.66, ">", ts, "#E5E1EA") + c.text(STM, tx + w1 + 0.6, y + s * 0.66, "_", ts, GREEN)
    elif kind == "c":
        art = base("#22141A", "#EF5B63", 0.4) + brand("c", lx, ly, inner, "#F0626A")
    elif kind == "js":
        art = base("#F7DF1E", "#FFE95A", 0.7) + brand("javascript", lx - 0.4, ly - 0.4, inner + 0.8, "#15161C")
    elif kind == "php":
        art = base("#191735", "#777BB4", 0.55) + brand("php", lx, ly, inner, "#B2ABF5")
    elif kind == "burp":
        cx, cy = x + s / 2, y + s / 2
        k = s / 26
        bolt = (
            f'<path d="M {n(cx + 1.8 * k)} {n(cy - 9.2 * k)} L {n(cx - 7.2 * k)} {n(cy + 1.5 * k)} '
            f'H {n(cx - 1.2 * k)} L {n(cx - 3.0 * k)} {n(cy + 9.2 * k)} L {n(cx + 7.2 * k)} {n(cy - 2.0 * k)} '
            f'H {n(cx + 1.0 * k)} Z" fill="#FFF3EA"/>'
        )
        art = rect(x, y, s, s, r, fill="#FF6633") + rect(x, y, s, s, r, fill="none", stroke="#FFC2A3", sw=1, opacity=0.55) + bolt
    elif kind == "caido":
        cx, cy = x + s / 2, y + s / 2
        k = s / 26
        star = (
            f"M {n(cx)} {n(cy - 8.4 * k)} L {n(cx + 1.9 * k)} {n(cy - 1.9 * k)} L {n(cx + 8.4 * k)} {n(cy)} "
            f"L {n(cx + 1.9 * k)} {n(cy + 1.9 * k)} L {n(cx)} {n(cy + 8.4 * k)} L {n(cx - 1.9 * k)} {n(cy + 1.9 * k)} "
            f"L {n(cx - 8.4 * k)} {n(cy)} L {n(cx - 1.9 * k)} {n(cy - 1.9 * k)} Z"
        )
        art = base("#14131D") + circle(cx, cy, 9.4 * k, fill="none", stroke="#EDEAF6", sw=1.6 * k) + path(star, fill="#EDEAF6") + circle(cx, cy, 1.5 * k, fill="#0B0C12")
    elif kind == "zap":
        art = base("#0E2238", "#2E9BFF", 0.45) + brand("zap", lx - 0.5, ly - 0.5, inner + 1, "#3FA9FF")
    elif kind in ("sqlmap", "nuclei", "nmap", "subfinder", "httpx", "katana", "ffuf", "gobuster"):
        conf = {
            "sqlmap": ("S", "#FF5A6A", "#28121A", None),
            "nuclei": ("N", "#8FD4FF", "#122746", None),
            "nmap": ("N", "#43F59A", "#0E2820", "radar"),
            "subfinder": ("S", "#59B8FF", "#0F2238", None),
            "httpx": ("h", "#7CD8FF", "#10283A", "bars"),
            "katana": ("K", "#F2EEF8", "#191521", "slash"),
            "ffuf": ("f", "#C59CFF", "#1C1330", None),
            "gobuster": ("G", "#43E0C2", "#0C2A2A", None),
        }[kind]
        ch, col, bgc, deco = conf
        ts = s * 0.62
        tw = text_width(STM, ch, ts)
        tx = x + (s - tw) / 2
        ty = y + s * 0.71
        art = base(bgc, col, 0.32) + c.text(STM, tx, ty, ch, ts, col)
        if deco == "radar":
            art += circle(x + s * 0.76, y + s * 0.25, s * 0.075, fill=col)
            art += circle(x + s * 0.76, y + s * 0.25, s * 0.15, fill="none", stroke=col, sw=1, opacity=0.55)
        elif deco == "bars":
            art += path(f"M {n(x + s * 0.7)} {n(y + s * 0.26)} l 2.0 2.0 l -2.0 2.0 M {n(x + s * 0.79)} {n(y + s * 0.26)} l 2.0 2.0 l -2.0 2.0", stroke=col, sw=1.2, opacity=0.8)
        elif deco == "slash":
            art += path(f"M {n(x + s * 0.66)} {n(y + s * 0.22)} L {n(x + s * 0.86)} {n(y + s * 0.22)}", stroke=PURPLE, sw=1.8, opacity=0.9)
    elif kind == "linux":
        cx, cy = x + s / 2, y + s / 2
        k = s / 32
        art = base("#12131C") + (
            f'<g transform="translate({n(cx)} {n(cy)}) scale({n(k)})">'
            + ellipse(0, 3.2, 8.6, 10.2, fill="#15151C")
            + ellipse(-8.2, 4.6, 3.0, 7.4, fill="#15151C", extra=' transform="rotate(22 -8.2 4.6)"')
            + ellipse(8.2, 4.6, 3.0, 7.4, fill="#15151C", extra=' transform="rotate(-22 8.2 4.6)"')
            + ellipse(0, 4.4, 5.6, 7.6, fill="#F4F1F8")
            + circle(0, -7.4, 5.6, fill="#15151C")
            + ellipse(-2.4, -8.0, 1.5, 1.9, fill="#FFFFFF") + circle(-2.2, -7.8, 0.9, fill="#15151C")
            + ellipse(2.4, -8.0, 1.5, 1.9, fill="#FFFFFF") + circle(2.6, -7.8, 0.9, fill="#15151C")
            + path("M -3.2 -4.4 L 0 -1.8 L 3.2 -4.4 L 1.8 -2.4 L 0 -1.2 L -1.8 -2.4 Z", fill="#F6A821")
            + ellipse(-4.4, 12.2, 4.6, 2.2, fill="#F6A821")
            + ellipse(4.4, 12.2, 4.6, 2.2, fill="#F6A821")
            + "</g>"
        )
    elif kind == "docker":
        art = base("#0E1B2E", "#2E86D8", 0.4) + brand("docker", lx, ly, inner, "#4AA8F5")
    elif kind == "git":
        art = base("#26130F", "#F0503A", 0.35) + brand("git", lx, ly, inner, "#F0503A")
    elif kind == "github":
        art = base("#181920") + brand("github", lx, ly, inner, "#EAE7F2")
    else:
        raise KeyError(kind)
    return art


ENV_CARDS = [
    ("languages", "LANGUAGES & SCRIPTING", [("python", 26), ("go", 26), ("bash", 26), ("c", 26), ("js", 26), ("php", 26)], 4.4),
    ("webapi", "WEB & API TESTING", [("burp", 28), ("caido", 28), ("zap", 28), ("sqlmap", 28), ("nuclei", 28)], 9.0),
    ("recon", "RECONNAISSANCE", [("nmap", 26), ("subfinder", 26), ("httpx", 26), ("katana", 26), ("ffuf", 26), ("gobuster", 26)], 4.4),
    ("systems", "SYSTEMS & INFRASTRUCTURE", [("linux", 32), ("docker", 32), ("git", 32), ("github", 32)], 9.0),
]


def build_environment():
    for key, title, tiles, gap in ENV_CARDS:
        c = Canvas(203, 80, title.title() + " — tools")
        # visible card: local x 5..198 (193 wide), y 2..74 (72 tall)
        vx, vy, vw, vh = 5, 2, 193, 72
        c.add(card(c, vx, vy, vw, vh, "#8A72C6", r=9, tone=0.13, border=0.56, glow_op=0.24))
        ts, tls = 12.1, 0.85
        c.add(glow(c, c.text(STM, vx + 10, vy + 18, title, ts, PURPLE, ls=tls), 2.0, 0.38))
        c.add(c.text(STM, vx + 10, vy + 18, title, ts, PURPLE, ls=tls))
        gline = c.lingrad(c.new_id("el"), [(0, PURPLE, 0.55), (0.7, PURPLE, 0.16), (1, PURPLE, 0.0)], 0, 0, 1, 0)
        c.add(rect(vx + 10, vy + 24.2, vw - 20, 1.0, fill=gline))
        count = len(tiles)
        ts_list = [t[1] for t in tiles]
        total = sum(ts_list) + gap * (count - 1)
        tx = vx + (vw - total) / 2
        ty = vy + (30 if count != 4 else 29)
        for i, (kind, size) in enumerate(tiles):
            c.add(tile_logo(c, kind, tx, ty, size, i))
            tx += size + gap
        c.save(f"env-{key}.svg")



# ===========================================================================
# 04 // RESEARCH & TOOLING  +  05 // FIELD NOTES  +  illustration
# ===========================================================================
def build_research_and_notes():
    # ---------- 04 text block (width 342) ----------
    H04 = 116
    c4 = Canvas(342, H04, "04 // Research & Tooling — custom security tooling")
    bgfill(c4)
    c4.add(header_at(c4, "04", "RESEARCH & TOOLING", 16, 4, 334, kind="terminal", icon_color=GREEN, size=18.6))
    lines4 = [
        "I develop and maintain custom tools to",
        "automate repetitive workflows and",
        "explore new attack vectors.",
    ]
    s4, ls4, lh4 = 13.0, 0.05, 19.1
    for i, ln in enumerate(lines4):
        assert text_width(JBM, ln, s4, ls4) <= 312
        c4.add(c4.text(JBM, 16, 51 + i * lh4, ln, s4, TEXT, ls=ls4))
    c4.save("research-04.svg")

    # ---------- 05 text block (width 308) ----------
    c5 = Canvas(308, H04, "05 // Field Notes — experiments, assessments and research notes")
    bgfill(c5)
    c5.add(header_at(c5, "05", "FIELD NOTES", 18, 4, 300, kind="doc", icon_color=PURPLE, size=18.6))
    lines5 = [
        "Technical experiments, security",
        "assessments, vulnerable",
        "environments and everything I",
        "learn along the way.",
    ]
    for i, ln in enumerate(lines5):
        assert text_width(JBM, ln, s4, ls4) <= 268
        c5.add(c5.text(JBM, 20, 51 + i * lh4, ln, s4, TEXT, ls=ls4))
    c5.save("notes-05.svg")

    # ---------- illustration card (width 196, height 120) ----------
    Hc = H04
    ca = Canvas(196, Hc, "Torii gate, Mount Fuji and the vertical inscription 生きる (to live)")
    bgfill(ca)
    # visible card: local x 0..180, y 0..118 ; outer box 196 x 120
    vx, vy, vw, vh = 0, 0, 180, 114
    ca.d(f'<clipPath id="artClip"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="9"/></clipPath>')
    ca.add(rect(vx, vy, vw, vh, 9, fill="#0B0B13"))
    ca.lingrad("artBg", [(0, "#6B3FD4", 0.16), (0.55, "#3A2470", 0.05), (1, "#090A0D", 0.0)], 0, 0, 1, 1, "objectBoundingBox")
    ca.add(rect(vx, vy, vw, vh, 9, fill="url(#artBg)"))
    ca.add(rect(vx, vy, vw, vh, 9, fill="none", stroke=PURPLE, sw=2.0, opacity=0.35, extra=f' filter="url(#{ca.ensure_blur(3)})"'))
    ca.add(rect(vx, vy, vw, vh, 9, fill="none", stroke="#9678E0", sw=1.3, opacity=0.62))
    purple_line = "#B185FF"
    inner = []
    # tiny prompt
    inner.append(ca.text(STM, 9, 17, ">_", 10.5, GREEN, ls=0.3))
    # sun disc
    inner.append(circle(132, 33, 10.0, fill="none", stroke=purple_line, sw=1.4, opacity=0.6))
    inner.append(circle(132, 33, 14.2, fill="none", stroke=purple_line, sw=0.8, opacity=0.28))
    # torii gate (centered around x=62)
    cx = 62
    gate = (
        f"M {cx - 39} 35 C {cx - 27} 32.5 {cx - 13} 31.5 {cx} 31.5 C {cx + 13} 31.5 {cx + 27} 32.5 {cx + 39} 35 "
        f"L {cx + 36} 40.4 C {cx + 24} 38.2 {cx + 12} 37.4 {cx} 37.4 C {cx - 12} 37.4 {cx - 24} 38.2 {cx - 36} 40.4 Z"
    )
    inner.append(path(gate, fill="#0B0B13", stroke=purple_line, sw=1.6))
    inner.append(line(cx - 27, 47.4, cx + 27, 47.4, purple_line, 1.7))
    inner.append(line(cx - 4.6, 37.6, cx - 4.6, 47.4, purple_line, 1.5))
    inner.append(line(cx + 4.6, 37.6, cx + 4.6, 47.4, purple_line, 1.5))
    inner.append(line(cx - 21, 41.2, cx - 21, 86, purple_line, 2.1))
    inner.append(line(cx + 21, 41.2, cx + 21, 86, purple_line, 2.1))
    inner.append(line(cx - 26, 86, cx - 16, 86, purple_line, 2.0))
    inner.append(line(cx + 16, 86, cx + 26, 86, purple_line, 2.0))
    inner.append(line(cx - 1.2, 31.5, cx - 1.2, 26.4, purple_line, 1.4))
    inner.append(line(cx + 1.2, 31.5, cx + 1.2, 26.4, purple_line, 1.4))
    inner.append(line(cx - 3.6, 26.4, cx + 3.6, 26.4, purple_line, 1.4))
    # mount fuji
    fuji = "M 98 100 L 120 60 L 124 64 L 129 59 L 134 65 L 139 61 L 152 100 Z"
    inner.append(path(fuji, fill="#11101E", stroke=purple_line, sw=1.6))
    inner.append(path("M 120 60 L 124 64 L 129 59 L 134 65 L 139 61 L 136.4 69.5 L 132 66.4 L 127.4 71 L 123 67 L 119 69.5 Z", fill="none", stroke=purple_line, sw=1.15, opacity=0.8))
    inner.append(path("M 131 74 C 129.4 83 128.4 91 127.6 97 M 139 74 C 141 83 143 91 145 97", fill="none", stroke=purple_line, sw=0.9, opacity=0.45))
    # mist / ground texture
    for (x1, x2, yy, op) in [(22, 50, 95.5, 0.5), (72, 94, 99.5, 0.45), (100, 146, 104.5, 0.5), (28, 58, 105.5, 0.3), (112, 156, 109, 0.3)]:
        inner.append(line(x1, yy, x2, yy, purple_line, 1.0, op, dash="1 2.6"))
    # stars / small crosses
    for (sx, sy, r_) in [(16, 38, 2.2), (38, 20, 1.8), (92, 24, 2.0), (108, 46, 1.6), (22, 68, 1.6), (148, 20, 1.8), (104, 84, 1.4)]:
        inner.append(path(f"M {sx - r_} {sy} H {sx + r_} M {sx} {sy - r_} V {sy + r_}", stroke=purple_line, sw=0.9, opacity=0.55))
    # vertical inscription 生きる (to live)
    for ch, ky in zip("生きる", [41, 62, 83]):
        inner.append(ca.text(CJK, 155.5, ky, ch, 15.0, PURPLE, ls=0))
    art = "".join(inner)
    art = "".join(inner)
    ca.add(f'<g clip-path="url(#artClip)">')
    ca.add(glow(ca, art, 2.6, 0.5))
    ca.add(art)
    # frame ticks
    ca.add(rect(vx + vw - 14, vy + 8, 7, 1.6, fill=GREEN, opacity=0.7))
    ca.add("</g>")
    ca.save("notes-art.svg")

    # ---------- project cards ----------
    # Lunatic (green): box 186 x 58, card local x 16..180, y 0..52
    cl = Canvas(186, 56, "Lunatic — passive subdomain reconnaissance toolkit written in Go (github.com/lunalully/lunatic)")
    bgfill(cl)
    cl.add(card(cl, 16, 0, 164, 52, GREEN, r=9, tone=0.2, border=0.68, glow_op=0.45))
    cl.add(glow(cl, cl.text(STM, 27, 33, ">", 20, GREEN, ls=0), 2.4, 0.55))
    cl.add(glow(cl, cl.text(STM, 38, 33, "_", 20, GREEN, ls=0), 2.4, 0.55))
    cl.add(cl.text(CHAKRA, 57, 22.5, "Lunatic", 15.6, TEXT, ls=0.2))
    cl.add(cl.text(STM, 57, 39, "Passive Recon · Go", 9.7, GREEN, ls=0.55))
    cl.save("proj-lunatic.svg")
    # Koffuster (purple): box 172 x 58, card local x 4..168, y 0..52
    ck = Canvas(172, 56, "Koffuster — active enumeration utility written in KOF (github.com/lunalully/koffuster)")
    bgfill(ck)
    ck.add(card(ck, 4, 0, 164, 52, PURPLE, r=9, tone=0.21, border=0.68, glow_op=0.45))
    wr = f'<g color="{PURPLE}">{icon(ICON_WRENCH, 19, 13, 25)}</g>'
    ck.add(glow(ck, wr, 2.4, 0.5))
    ck.add(ck.text(CHAKRA, 52, 22.5, "Koffuster", 15.6, TEXT, ls=0.2))
    ck.add(ck.text(STM, 52, 39, "Active Enumeration", 9.7, PURPLE, ls=0.5))
    ck.save("proj-koffuster.svg")

    # ---------- Explore Repositories button ----------
    cb = Canvas(252, 56, "Explore repositories")
    bgfill(cb)
    bx, by, bw, bh = 2, 5, 236, 38
    cb.add(card(cb, bx, by, bw, bh, PURPLE, r=10, tone=0.2, border=0.72, glow_op=0.45))
    gh = brand("github", bx + 13, by + 8, 22, PURPLE)
    cb.add(glow(cb, gh, 2.2, 0.45))
    cb.add(cb.text(JBM_M, bx + 44, by + 23.7, "Explore Repositories", 12.6, PURPLE_HI, ls=0.2))
    ar = f'<g color="{PURPLE}">{icon(ICON_ARROW, bx + bw - 32, by + 10.5, 17)}</g>'
    cb.add(glow(cb, ar, 2.2, 0.5))
    cb.save("btn-repos.svg")


# ===========================================================================
# 06 // TELEMETRY + 07 // UPLINK
# ===========================================================================
LANG_COLORS = {
    "Python": "#B78AFF", "Go": "#43F59A", "HTML": "#FFAA55", "CSS": "#7C5CFF",
    "TypeScript": "#E2D3FF", "Shell": "#CDB6F5", "JavaScript": "#FFD166", "C": "#9B8BD0",
    "Others": "#625E70",
}
MUTED_BORDER = "#8B79BE"


def build_telemetry():
    act = DATA["activity"]
    prof = DATA["profile"]
    updated = DATA["updated_at"][:10]

    # ---------------- activity panel ----------------
    c = Canvas(252, 124, f"GitHub activity — {act['commits']} commits in the last 12 months, {prof['public_repos']} public repositories, {prof['stars']} stars")
    bgfill(c)
    vx, vy, vw, vh = 16, 0, 236, 116
    c.add(card(c, vx, vy, vw, vh, MUTED_BORDER, r=10, tone=0.1, border=0.55, glow_op=0.25))
    c.add(c.text(STM, vx + 13, vy + 19, "LUNA // GITHUB ACTIVITY", 12.2, PURPLE, ls=1.0))
    gline = c.lingrad(c.new_id("tl"), [(0, PURPLE, 0.5), (0.75, PURPLE, 0.12), (1, PURPLE, 0.0)], 0, 0, 1, 0)
    c.add(rect(vx + 13, vy + 25, vw - 26, 1.0, fill=gline))
    stats = [(f"{act['commits']}", "Commits · 1y"), (f"{prof['public_repos']}", "Repositories"), (f"{prof['stars']}", "Stars")]
    colx = [vx + 14, vx + 94, vx + 170]
    for (val, label), sx in zip(stats, colx):
        v = c.text(CHAKRA, sx, vy + 52, val, 26.5, PURPLE, ls=0.2)
        c.add(glow(c, v, 3.0, 0.42))
        c.add(c.text(STM, sx, vy + 65, label, 9.4, MUTED, ls=0.35))
    # weekly activity bars from the real 53-week calendar
    weeks = act["weeks"][-53:]
    mx = max(weeks) or 1
    bx0, pitch, bw, base_y, max_h = vx + 14, 3.955, 2.8, vy + 104.5, 29.0
    c.d('<linearGradient id="actBar" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#6F45D8"/><stop offset="1" stop-color="#C59CFF"/></linearGradient>')
    bars = []
    for i, val in enumerate(weeks):
        if val <= 0:
            continue
        h = max(1.6, (val / mx) ** 0.62 * max_h)
        x = bx0 + i * pitch
        is_last = i == len(weeks) - 1
        col = GREEN if is_last else "url(#actBar)"
        bars.append(rect(x, base_y - h, bw, h, 0.7, fill=col, opacity=0.95))
    c.add("".join(bars))
    c.add(line(bx0 - 2, base_y + 0.9, bx0 + 52 * pitch + bw + 4, base_y + 0.9, MUTED_BORDER, 0.9, 0.35))
    c.save("telemetry-activity.svg")

    # ---------------- languages panel ----------------
    langs = DATA["languages"]["items"]
    total = DATA["languages"]["total_bytes"]
    desc = ", ".join(f"{it['name']} {it['pct']}%" for it in langs)
    c = Canvas(266, 124, f"Language breakdown across public repositories (by bytes): {desc}")
    bgfill(c)
    vx, vy, vw, vh = 6, 0, 242, 116
    c.add(card(c, vx, vy, vw, vh, MUTED_BORDER, r=10, tone=0.1, border=0.55, glow_op=0.25))
    c.add(c.text(STM, vx + 13, vy + 19, "LANGUAGES // REPOSITORIES", 12.2, PURPLE, ls=1.0))
    gline = c.lingrad(c.new_id("tl"), [(0, PURPLE, 0.5), (0.75, PURPLE, 0.12), (1, PURPLE, 0.0)], 0, 0, 1, 0)
    c.add(rect(vx + 13, vy + 25, vw - 26, 1.0, fill=gline))
    cx, cy, r, sw = vx + 48, vy + 70.5, 26.0, 12.0
    circ = 2 * 3.141592653589793 * r
    off = 0.0
    c.add(circle(cx, cy, r, fill="none", stroke="#1B1B27", sw=sw))
    for it in langs:
        col = LANG_COLORS.get(it["name"], "#8E8A9A")
        frac = it["bytes"] / total if total else 0
        seg = frac * circ
        if seg <= 0:
            continue
        gap = min(1.6, seg * 0.25)
        c.add(circle(cx, cy, r, fill="none", stroke=col, sw=sw, extra=f' stroke-dasharray="{n(max(0.1, seg - gap))} {n(circ - max(0.1, seg - gap))}" stroke-dashoffset="{n(-off)}" transform="rotate(-90 {cx} {cy})"'))
        off += seg
    leg_x, leg_r = vx + 100, vx + vw - 14
    for i, it in enumerate(langs):
        yy = vy + 42 + i * 12.2
        col = LANG_COLORS.get(it["name"], "#8E8A9A")
        c.add(circle(leg_x, yy - 3.4, 2.7, fill=col))
        c.add(c.text(JBM, leg_x + 8, yy, it["name"], 10.0, TEXT, ls=0.0))
        c.add(c.text(JBM, leg_r, yy, f"{it['pct']:.1f}%", 10.0, "#C9C3D6", ls=0.0, anchor="end"))
    c.save("telemetry-languages.svg")


def build_uplink():
    # ---------------- LinkedIn button ----------------
    c = Canvas(156, 46, "LinkedIn — Luna Ferreira Reges (linkedin.com/in/luna-ferreira-reges)")
    bgfill(c)
    bx, by, bw, bh = 6, 5, 148, 38
    c.add(card(c, bx, by, bw, bh, PURPLE, r=10, tone=0.22, border=0.78, glow_op=0.5))
    in_art = f'<g color="{PURPLE}">{icon(ICON_LINKEDIN, bx + 12, by + 9, 20)}</g>'
    c.add(glow(c, in_art, 2.2, 0.5))
    c.add(c.text(JBM_M, bx + 42, by + 23.6, "LinkedIn", 12.8, "#E3D2FF", ls=0.2))
    ar = f'<g color="{PURPLE}">{icon(ICON_ARROW, bx + bw - 31, by + 10.5, 17)}</g>'
    c.add(glow(c, ar, 2.2, 0.5))
    c.save("btn-linkedin.svg")

    # ---------------- Portfolio button ----------------
    c = Canvas(172, 46, "Portfolio — lunalully.github.io/Cybersecurity-Portifolio")
    bgfill(c)
    bx, by, bw, bh = 6, 5, 150, 38
    c.add(card(c, bx, by, bw, bh, ORANGE, r=10, tone=0.2, border=0.78, glow_op=0.5))
    gl = f'<g color="{ORANGE}">{icon(ICON_GLOBE, bx + 12, by + 9, 20)}</g>'
    c.add(glow(c, gl, 2.2, 0.5))
    c.add(c.text(JBM_M, bx + 42, by + 23.6, "Portfolio", 12.8, "#FFD3A0", ls=0.2))
    ar = f'<g color="{ORANGE}">{icon(ICON_ARROW, bx + bw - 31, by + 10.5, 17)}</g>'
    c.add(glow(c, ar, 2.2, 0.5))
    c.save("btn-portfolio.svg")

    # ---------------- terminal exit + rule (right aligned box 328) ----------------
    c = Canvas(328, 32, "luna@research:~$ exit")
    bgfill(c)
    seq = [("luna@research", "#DCEFE4"), (":", MUTED), ("~", PURPLE), ("$", GREEN), (" exit", "#DCEFE4")]
    tx, ty, ts, tls = 6, 15, 14.2, 0.35
    x = tx
    parts = []
    for text, col in seq:
        parts.append(c.text(STM, x, ty, text, ts, col, ls=tls))
        x += text_width(STM, text, ts, tls)
    cur = rect(x + 5, ty - 12.2, 8.4, 14.2, 1.6, fill=GREEN)
    c.add(glow(c, "".join(parts), 2.0, 0.3))
    c.add(glow(c, cur, 3.0, 0.8))
    rule = chevron_rule(c, tx, 312, 27.0, PURPLE, 0.6, 1.2)
    c.add(glow(c, rule, 2.0, 0.35))
    c.add(rule)
    c.save("uplink-terminal.svg")


# ===========================================================================
# footer
# ===========================================================================
def build_footer():
    Wc = 846
    c = Canvas(Wc, 52, "Independent thinking. Technical evidence. Offensive research.")
    bgfill(c)
    # diagonal hatches left & right
    def hatch(x0, flip=False):
        out = []
        for i in range(5):
            x = x0 + i * 15.5
            out.append(path(f"M {n(x)} 29 L {n(x + 7.5)} 14.5 L {n(x + 16)} 14.5 L {n(x + 8.5)} 29 Z", fill=PURPLE))
        return "".join(out)
    left_h = hatch(16)
    right_h = hatch(846 - 16 - 5 * 15.5 - 8.5 + 0)  # mirror positions
    # build right hatch by mirroring left around center
    rparts = []
    for i in range(5):
        x = Wc - 16 - (i * 15.5) - 16
        rparts.append(path(f"M {n(x + 16)} 29 L {n(x + 8.5)} 14.5 L {n(x)} 14.5 L {n(x + 7.5)} 29 Z", fill=PURPLE))
    right_h = "".join(rparts)
    c.add(glow(c, left_h + right_h, 3.0, 0.5))
    tag = "INDEPENDENT THINKING. TECHNICAL EVIDENCE. OFFENSIVE RESEARCH."
    fs, fls = 12.9, 2.65
    tw = text_width(STM, tag, fs, fls)
    cx = Wc / 2
    t = c.text(STM, cx, 27.0, tag, fs, PURPLE, ls=fls, anchor="middle")
    c.add(glow(c, t, 3.0, 0.5))
    y = 22.8
    ll = (cx - tw / 2) - 26
    rl = (cx + tw / 2) + 26
    c.add(line(100, y, ll, y, PURPLE, 1.1, 0.45))
    c.add(line(rl, y, 746, y, PURPLE, 1.1, 0.45))
    c.add(circle(98, y, 1.5, fill=PURPLE, opacity=0.7))
    c.add(circle(748, y, 1.5, fill=PURPLE, opacity=0.7))
    c.save("footer.svg")


# ===========================================================================
# entry
# ===========================================================================
def build_all():
    from banner import build_banner

    build_banner().save("banner.svg")
    build_nav()
    build_divider()
    build_marker()
    build_headers()
    build_profile()
    build_disciplines()
    build_environment()
    build_research_and_notes()
    build_telemetry()
    build_uplink()
    build_footer()
    build_readme()




# ===========================================================================
# README.md
# ===========================================================================
def tag(name, w, alt, align="top"):
    return f'<img src="assets/{name}" width="{w}" alt="{esc(alt)}"' + (f' align="{align}"' if align else "") + ">"


def a(url, inner, title=None):
    t = f' title="{esc(title)}"' if title else ""
    return f'<a href="{url}"{t}>{inner}</a>'


ALT = {
    "banner.svg": "Luna Ferreira Reges — Web / API Security Research. ANIME CYBERPUNK HERO WITH A MASKED HACKER, KATANA, MOON AND PAGODA",
    "nav.svg": "Focus areas: Web Security · API Security · AppSec · Vulnerability Research",
}


def build_readme():
    def row(*parts):
        return "".join(parts)

    divider = "<br>" + tag("divider.svg", 846, "Neon divider")
    out = []
    out.append("<!-- Profile README for lunalully. Generated by tools/build.py — edit content there, then run `python3 tools/build.py`. -->")
    out.append("")
    # ---- hero + nav -------------------------------------------------------
    out.append('<p align="center">')
    out.append(tag("banner.svg", 846, "Luna Ferreira Reges — Web / API Security Research (cyberpunk hero banner with masked hacker, katana, pagoda and purple moon)"))
    out.append("<br>")
    out.append(tag("nav.svg", 846, "Web Security · API Security · AppSec · Vulnerability Research"))
    out.append("</p>")
    out.append("")
    # ---- 01 profile -------------------------------------------------------
    out.append('<p align="left">')
    out.append(tag("header-01.svg", 846, "01 // Profile"))
    out.append("<br>")
    out.append(row(
        tag("profile-text.svg", 630, "I work with offensive security, focusing on web application penetration testing and API security assessments. My work covers authentication and authorization testing, attack surface analysis and vulnerability research. I build custom tools, automate workflows and study how software breaks. Less assumptions. More requests. More evidence."),
        tag("terminal.svg", 216, "Terminal card: OS Linux · Mindset Red Team · Focus Web & API · Status Online"),
    ))
    out.append(divider)
    out.append("</p>")
    out.append("")
    # ---- 02 disciplines ---------------------------------------------------
    out.append('<p align="center">')
    out.append(tag("header-02.svg", 846, "02 // Security Disciplines"))
    out.append("<br>")
    out.append(row(
        tag("card-web.svg", 423, "Web Application Security: Authentication & Session Management, Authorization & Access Control, IDOR / BOLA, Business Logic Vulnerabilities, Injection Attacks, Client-Side Security"),
        tag("card-api.svg", 423, "API Security: REST API Security, Endpoint Discovery, Authentication Testing, Authorization Testing, API Attack Surface Analysis"),
    ))
    out.append("<br>")
    out.append(row(
        tag("card-appsec.svg", 423, "Application Security: Vulnerability Assessment, Security Testing, Security Misconfigurations, JavaScript Analysis, HTTP Protocol Analysis"),
        tag("card-offsec.svg", 423, "Offensive Research: Reconnaissance, Exploitation Research, Custom Tooling, Red Team Operations, Malware Research"),
    ))
    out.append(divider)
    out.append("</p>")
    out.append("")
    # ---- 03 technical environment ----------------------------------------
    out.append('<p align="center">')
    out.append(tag("header-03.svg", 846, "03 // Technical Environment"))
    out.append("<br>")
    out.append(row(
        tag("env-languages.svg", 203, "Languages & Scripting: Python, Go, Bash, C, JavaScript, PHP"),
        tag("env-webapi.svg", 203, "Web & API Testing: Burp Suite, Caido, OWASP ZAP, SQLMap, Nuclei"),
        tag("env-recon.svg", 203, "Reconnaissance: Nmap, Subfinder, httpx, Katana, ffuf, Gobuster"),
        tag("env-systems.svg", 203, "Systems & Infrastructure: Linux, Docker, Git, GitHub"),
    ))
    out.append(divider)
    out.append("</p>")
    out.append("")
    # ---- 04 research + 05 field notes ------------------------------------
    out.append('<p align="left">')
    out.append(row(
        tag("research-04.svg", 342, "04 // Research & Tooling — I develop and maintain custom tools to automate repetitive workflows and explore new attack vectors."),
        tag("notes-05.svg", 308, "05 // Field Notes — Technical experiments, security assessments, vulnerable environments and everything I learn along the way."),
        tag("notes-art.svg", 196, "Line-art illustration: torii gate, Mount Fuji and the vertical inscription 生きる (to live)"),
    ))
    out.append("<br>")
    out.append(row(
        a(URL_LUNATIC, tag("proj-lunatic.svg", 186, "Lunatic — passive subdomain reconnaissance toolkit in Go (opens github.com/lunalully/lunatic)"), "Lunatic — passive subdomain reconnaissance in Go"),
        a(URL_KOFFUSTER, tag("proj-koffuster.svg", 172, "Koffuster — active enumeration utility in KOF (opens github.com/lunalully/koffuster)"), "Koffuster — active enumeration utility"),
        a(URL_REPOS, tag("btn-repos.svg", 252, "Explore repositories (opens github.com/lunalully?tab=repositories)"), "Explore repositories"),
    ))
    out.append(divider)
    out.append("</p>")
    out.append("")
    # ---- 06 telemetry + 07 uplink ----------------------------------------
    act, prof, la = DATA["activity"], DATA["profile"], DATA["languages"]
    lang_desc = ", ".join(f"{i['name']} {i['pct']}%" for i in la["items"])
    out.append('<p align="left">')
    out.append(row(
        tag("header-06.svg", 518, "06 // Telemetry"),
        tag("header-07.svg", 328, "07 // Uplink"),
    ))
    out.append("<br>")
    out.append(row(
        tag("telemetry-activity.svg", 252, f"GitHub activity (live data, updated {DATA['updated_at'][:10]}): {act['commits']} commits in the last 12 months, {prof['public_repos']} public repositories, {prof['stars']} stars — plus a 53-week contributions bar chart"),
        tag("telemetry-languages.svg", 266, f"Languages across public repositories by bytes: {lang_desc}"),
        a(URL_LINKEDIN, tag("btn-linkedin.svg", 156, "LinkedIn — open linkedin.com/in/luna-ferreira-reges"), "LinkedIn: Luna Ferreira Reges"),
        a(URL_PORTFOLIO, tag("btn-portfolio.svg", 172, "Portfolio — open lunalully.github.io/Cybersecurity-Portifolio"), "Portfolio: Cybersecurity-Portifolio"),
    ))
    out.append(divider)
    out.append("</p>")
    out.append('<p align="right">')
    out.append(tag("uplink-terminal.svg", 328, "luna@research:~$ exit"))
    out.append("</p>")
    out.append('<p align="center">')
    out.append(tag("footer.svg", 846, "Independent thinking. Technical evidence. Offensive research."))
    out.append("</p>")
    out.append("")
    readme = "\n".join(out) + "\n"
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(readme)
    return readme


if __name__ == "__main__":
    build_all()
    build_readme()
    print("assets + README built")
