"""banner.py — builds assets/banner.svg (846 x 266 hero banner).

Composition ("underground security research interface"):
  left  — terminal prompt (`whoami`), HUD strip, glitched identity title,
          two-tone discipline line, neon subcategories, hazard stripes
  right — vector neo-Tokyo night scene (violet moon, pagoda, sakura, skyline,
          HUD rings) with the sourced & palette-graded kunoichi cut-out
          (tools/art/kunoichi.webp) integrated over it.

Palette is strictly the redesigned one: #08090D / #101018 grounds,
#A855F7 violet (dominant), #E040FB magenta, #00F5FF cyan, #39FF88 green,
#FF9F43 orange, #E8E8F0 text.
"""

from __future__ import annotations

import base64
import math
import os
import random

from svgkit import (
    ART, BG, BG2, CJK, CYAN, DIM, FONTS, GREEN, INK, MAGENTA, MUTED, ORANGE, PANEL,
    RUSSO, STM, TEXT, VIOLET, VIOLET_DARK, VIOLET_DEEP, VIOLET_HI, VIOLET_INK,
    VIOLET_MID, W, Canvas, circle, ellipse, g, glow, line, n, path, rect, text_width,
)

H = 266
ART_DIR = ART


def data_uri(relpath: str, mime: str) -> str:
    p = os.path.join(ART_DIR, relpath) if not os.path.isabs(relpath) else relpath
    with open(p, "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode("ascii")


# ---------------------------------------------------------------------------
# sakura helpers
# ---------------------------------------------------------------------------
def petal(cx, cy, r, color, rot=0.0, op=0.9):
    d = (
        f"M 0 {-r} C {r * 0.62} {-r * 0.85} {r * 0.78} {-r * 0.1} {r * 0.34} {r * 0.52} "
        f"L 0 {r * 0.86} L {-r * 0.34} {r * 0.52} C {-r * 0.78} {-r * 0.1} {-r * 0.62} {-r * 0.85} 0 {-r} Z"
    )
    return g(path(d, fill=color), f"translate({n(cx)} {n(cy)}) rotate({n(rot)})", opacity=op)


def flower(cx, cy, r, color, rot=0.0, op=0.92, center="#FFE8FD"):
    parts = [petal(cx, cy, r, color, rot + i * 72, op) for i in range(5)]
    parts.append(circle(cx, cy, max(0.8, r * 0.24), fill=center, opacity=min(1, op + 0.05)))
    return "".join(parts)


def roof_d(cx, hw, yr, ye):
    return (
        f"M {n(cx - hw)} {n(ye - 3)} "
        f"C {n(cx - hw * 0.72)} {n(ye + 1.5)} {n(cx - hw * 0.52)} {n(ye + 1)} {n(cx - hw * 0.40)} {n(yr + 2)} "
        f"L {n(cx - hw * 0.27)} {n(yr)} L {n(cx + hw * 0.27)} {n(yr)} L {n(cx + hw * 0.40)} {n(yr + 2)} "
        f"C {n(cx + hw * 0.52)} {n(ye + 1)} {n(cx + hw * 0.72)} {n(ye + 1.5)} {n(cx + hw)} {n(ye - 3)} "
        f"L {n(cx + hw * 0.86)} {n(ye + 4.4)} L {n(cx - hw * 0.86)} {n(ye + 4.4)} Z"
    )


# ---------------------------------------------------------------------------
# right side: neo-Tokyo night scene (all vector)
# ---------------------------------------------------------------------------
def build_scene(c: Canvas):
    c.d(f'<clipPath id="bnClip"><rect x="0" y="0" width="{W}" height="{H}"/></clipPath>')

    # --- defs -----------------------------------------------------------------
    bg = c.lingrad("bnBg", [(0, "#0B0B16"), (0.5, BG), (1, "#06070B")], 0, 0, 0, 1)
    haze1 = c.radgrad("bnHaze1", [(0, VIOLET, 0.46), (0.55, VIOLET_DEEP, 0.2), (1, BG, 0)], 0.5, 0.5, 0.5)
    haze2 = c.radgrad("bnHaze2", [(0, MAGENTA, 0.24), (0.6, MAGENTA, 0.06), (1, BG, 0)], 0.5, 0.5, 0.5)
    halo = c.radgrad("bnMoonHalo", [(0, "#E9D5FF", 0.8), (0.36, VIOLET, 0.42), (0.68, VIOLET_DEEP, 0.15), (1, BG, 0)], 0.5, 0.5, 0.5)
    c.d(
        '<radialGradient id="bnMoonDisc" cx="628" cy="94" r="80" fx="614" fy="77" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#FCF7FF"/><stop offset="0.22" stop-color="#EAD3FF"/>'
        '<stop offset="0.48" stop-color="#C38BFF"/><stop offset="0.74" stop-color="#A855F7"/>'
        '<stop offset="1" stop-color="#7428E0"/></radialGradient>'
    )
    c.d('<clipPath id="bnMoonClip"><circle cx="630" cy="94" r="62"/></clipPath>')
    c.d('<linearGradient id="bnGround" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A0816" stop-opacity="0"/><stop offset="0.55" stop-color="#0A0814"/><stop offset="1" stop-color="#07080C"/></linearGradient>')

    out = ['<g clip-path="url(#bnClip)">']
    out.append(rect(0, 0, W, H, fill=bg))

    # subtle blueprint grid behind the scene
    grid = []
    for gx in range(400, 847, 26):
        grid.append(line(gx, 0, gx, H, VIOLET, 0.7, 0.05, cap="butt"))
    for gy in range(14, 267, 26):
        grid.append(line(360, gy, W, gy, VIOLET, 0.7, 0.045, cap="butt"))
    out.append("".join(grid))

    # atmosphere
    out.append(ellipse(640, 100, 330, 215, fill=haze1))
    out.append(ellipse(800, 160, 190, 190, fill=haze2))

    # --- HUD orbit rings behind the moon -------------------------------------
    hud = []
    mx, my = 630, 94
    hud.append(circle(mx, my, 80, fill="none", stroke=CYAN, sw=1.0, opacity=0.34, extra=' stroke-dasharray="2 6"'))
    hud.append(circle(mx, my, 92, fill="none", stroke=VIOLET, sw=1.4, opacity=0.42, extra=' stroke-dasharray="64 18 10 22" transform="rotate(-38 %d %d)"' % (mx, my)))
    hud.append(circle(mx, my, 104, fill="none", stroke=MAGENTA, sw=1.0, opacity=0.26, extra=' stroke-dasharray="22 12" transform="rotate(18 %d %d)"' % (mx, my)))
    for k in range(36):
        ang = k * math.tau / 36
        r1, r2 = 86, (91 if k % 3 == 0 else 89)
        hud.append(line(mx + math.cos(ang) * r1, my + math.sin(ang) * r1, mx + math.cos(ang) * r2, my + math.sin(ang) * r2, CYAN if k % 3 == 0 else VIOLET, 1.0, 0.45 if k % 3 == 0 else 0.28, cap="butt"))
    out.append("".join(hud))

    # --- distant skyline ------------------------------------------------------
    rnd = random.Random(19)
    sky = []
    x = 470
    while x < 846:
        bw = rnd.choice([13, 17, 21, 26, 32, 38])
        bh = rnd.randint(46, 120) if 520 < x < 800 else rnd.randint(28, 76)
        top = 268 - bh
        col = rnd.choice(["#110E20", "#140F26", "#0E0C1A", "#161029"])
        sky.append(rect(x, top, bw, bh + 8, fill=col, opacity=0.94))
        if rnd.random() < 0.4:
            sky.append(rect(x + bw * 0.28, top - 7, bw * 0.44, 7, fill=col, opacity=0.94))
        if rnd.random() < 0.34:
            ax = x + bw * rnd.uniform(0.3, 0.7)
            sky.append(line(ax, top - 6, ax, top - rnd.randint(12, 22), "#2B2350", 1.1, 0.9))
            sky.append(circle(ax, top - 22, 1.3, fill=MAGENTA if rnd.random() < 0.5 else CYAN, opacity=0.8))
        # vertical neon edge signs
        if rnd.random() < 0.22:
            sc = rnd.choice([MAGENTA, CYAN, VIOLET, ORANGE])
            sx = x + bw - 3.2 if rnd.random() < 0.5 else x + 1.2
            sky.append(rect(sx, top + 8, 2.0, rnd.randint(10, 22), fill=sc, opacity=0.65))
        cols = max(1, int(bw // 6))
        rows = int(bh // 8)
        for cc in range(cols):
            for rr in range(rows):
                if rnd.random() < 0.23:
                    wx = x + 2.6 + cc * (bw - 5) / max(1, cols)
                    wy = top + 5 + rr * 8
                    colw = rnd.choices([VIOLET_HI, MAGENTA, CYAN, GREEN, VIOLET], [5, 2.4, 2.4, 1.2, 3])[0]
                    sky.append(rect(wx, wy, 1.8, 2.6, fill=colw, opacity=rnd.uniform(0.25, 0.78)))
        x += bw + rnd.choice([1, 2, 3, 5])
    out.append(g("".join(sky), opacity=0.92))

    # --- moon ------------------------------------------------------------------
    out.append(circle(mx, my, 120, fill=halo))
    out.append(circle(mx - 2, my, 62, fill="url(#bnMoonDisc)"))
    craters = [
        (608, 72, 11, 8, -20, 0.2), (632, 62, 7, 5, 15, 0.15), (648, 86, 13, 10, -10, 0.22),
        (614, 104, 15, 11, 25, 0.2), (636, 116, 9, 7, 0, 0.18), (658, 110, 5, 4, 10, 0.15),
        (598, 90, 6, 5, 0, 0.14), (626, 82, 4, 3, 30, 0.12), (664, 70, 6, 5, -15, 0.14),
    ]
    cr = []
    for (cx, cy, rx, ry, rot, op) in craters:
        cr.append(ellipse(cx, cy, rx, ry, fill="#4C1D95", opacity=op, extra=f' transform="rotate({rot} {cx} {cy})"'))
        cr.append(ellipse(cx - 1.2, cy - 1.4, rx * 0.7, ry * 0.55, fill="#F5EBFF", opacity=op * 0.3, extra=f' transform="rotate({rot} {cx} {cy})"'))
    out.append(f'<g clip-path="url(#bnMoonClip)">{"".join(cr)}</g>')
    out.append(circle(mx - 2, my, 62, fill="none", stroke="#F4E4FF", sw=1.4, opacity=0.62))
    out.append(circle(mx - 2, my, 62, fill="none", stroke=MAGENTA, sw=5, opacity=0.3, extra=f' filter="url(#{c.ensure_blur(7)})"'))

    # --- pagoda silhouette -----------------------------------------------------
    cx = 599
    pag = []
    tiers = [
        (92, 106, 30, 120, 14),
        (115, 130, 40, 146, 19),
        (140, 156, 50, 174, 25),
        (167, 184, 60, 209, 32),
    ]
    pag.append(line(cx, 44, cx, 98, "#0C0818", 2.8, cap="round"))
    for yy, hw in [(53, 3.4), (59, 5), (65, 6.6), (71, 8.2), (77, 9.8), (84, 11.4)]:
        pag.append(line(cx - hw, yy, cx + hw, yy, "#0C0818", 2.2, cap="round"))
    pag.append(circle(cx, 42.5, 2.8, fill="#0C0818"))
    pag.append(path(f"M {cx} 34 l 3.2 6 h -6.4 Z", fill="#0C0818"))
    for i, (yr, ye, hw, by, bw) in enumerate(tiers):
        pag.append(rect(cx - bw, ye + 2, bw * 2, by - ye - 2, fill="#0C0818"))
        pag.append(path(roof_d(cx, hw, yr, ye), fill="#0E091C"))
        pag.append(rect(cx - hw * 0.86, ye + 2.2, hw * 1.72, 2.5, fill="#1E123D", opacity=0.92))
        wy = ye + 5.6
        wh = min(8.0, by - wy - 1.6)
        k = 3 if i < 3 else 5
        span = bw * 2 - 7
        for j in range(k):
            wx = cx - bw + 4.2 + j * (span / max(1, k - 1)) - 1.0
            lit = (i, j) not in [(0, 1), (2, 0), (3, 2)]
            colw = "#F0B8FF" if lit else "#3C2166"
            pag.append(rect(wx, wy, 2.3, wh, fill=colw, opacity=0.95 if lit else 0.65))
            if lit:
                pag.append(rect(wx - 0.7, wy - 0.7, 3.7, wh + 1.4, fill=MAGENTA, opacity=0.26, extra=f' filter="url(#{c.ensure_blur(2.2)})"'))
        if i == 1:
            pag.append(circle(cx - bw - 3, ye + 6, 2.0, fill=CYAN, opacity=0.9))
            pag.append(circle(cx - bw - 3, ye + 6, 5.2, fill=CYAN, opacity=0.3, extra=f' filter="url(#{c.ensure_blur(2.8)})"'))
        if i == 2:
            pag.append(circle(cx + bw + 3, ye + 6, 2.1, fill=ORANGE, opacity=0.92))
            pag.append(circle(cx + bw + 3, ye + 6, 5.4, fill=ORANGE, opacity=0.32, extra=f' filter="url(#{c.ensure_blur(2.8)})"'))
    pag.append(rect(cx - 40, 205, 80, 5.5, fill="#0C0818"))
    pag.append(rect(cx - 31, 210.5, 62, 4.5, fill="#0B0716"))
    pag.append(rect(cx - 23, 215, 46, 20, fill="#0A0614"))
    out.append("".join(pag))
    # rim highlights on the pagoda roofs
    rims = []
    for (yr, ye, hw, by, bw) in tiers:
        rims.append(path(
            f"M {n(cx - hw)} {n(ye - 3)} C {n(cx - hw * 0.72)} {n(ye + 1.5)} {n(cx - hw * 0.52)} {n(ye + 1)} {n(cx - hw * 0.40)} {n(yr + 2)} L {n(cx - hw * 0.27)} {n(yr)}",
            stroke="#C9A2FF", sw=1.1, opacity=0.72,
        ))
        rims.append(path(
            f"M {n(cx + hw * 0.27)} {n(yr)} L {n(cx + hw * 0.40)} {n(yr + 2)} C {n(cx + hw * 0.52)} {n(ye + 1)} {n(cx + hw * 0.72)} {n(ye + 1.5)} {n(cx + hw)} {n(ye - 3)}",
            stroke=MAGENTA, sw=1.0, opacity=0.5,
        ))
        rims.append(line(cx - bw, ye + 2.6, cx - bw, by - 1, VIOLET, 1.0, 0.5))
        rims.append(line(cx + bw, ye + 2.6, cx + bw, by - 1, CYAN, 0.9, 0.34))
    out.append("".join(rims))

    # --- ground haze -----------------------------------------------------------
    out.append(rect(0, 214, W, 52, fill="url(#bnGround)"))

    # --- sakura tree -----------------------------------------------------------
    trunk_fill = "#140D24"
    trunks = [
        "M 426 276 C 434 246 442 216 452 186 C 460 158 472 132 496 110 L 508 118 C 488 136 476 160 468 186 C 460 216 454 248 452 276 Z",
        "M 462 174 C 436 150 404 126 372 104 C 350 88 332 68 318 46 L 326 41 C 342 62 362 80 386 96 C 418 116 446 140 472 160 Z",
        "M 484 128 C 506 106 532 88 558 72 C 576 61 592 46 604 28 L 612 33 C 600 52 584 67 566 78 C 540 94 512 112 494 136 Z",
        "M 454 156 C 436 158 418 152 402 140 L 405 134 C 420 144 436 148 452 144 Z",
        "M 470 130 C 458 116 450 100 446 78 L 452 76 C 456 96 464 110 476 122 Z",
        "M 522 92 C 530 78 540 66 554 52 L 559 56 C 546 68 536 82 530 96 Z",
        "M 392 92 C 386 78 384 66 386 52 L 392 52 C 390 66 392 78 398 90 Z",
    ]
    tree = [path(d, fill=trunk_fill) for d in trunks]
    tree.append(path("M 428 274 C 436 244 444 214 453 186 C 461 158 474 133 496 112", stroke=VIOLET_MID, sw=1.5, opacity=0.7))
    tree.append(path("M 321 47 C 338 64 358 80 381 94 C 412 113 442 135 468 158", stroke=MAGENTA, sw=1.1, opacity=0.5))
    tree.append(path("M 488 126 C 508 104 532 88 556 72 C 572 61 590 46 604 28", stroke=CYAN, sw=1.0, opacity=0.45))
    out.append("".join(tree))

    # --- blossoms ----------------------------------------------------------------
    beds = [(486, 70, 64, 40), (396, 62, 58, 34), (556, 34, 42, 26), (462, 100, 32, 24), (596, 22, 28, 18)]
    for (bx, by, brx, bry) in beds:
        out.append(ellipse(bx, by, brx, bry, fill="#C026D3", opacity=0.22, extra=f' filter="url(#{c.ensure_blur(16)})"'))
    blossoms = []
    rnd = random.Random(23)
    clusters = [
        (486, 68, 36, 16, (3.4, 6.6)), (524, 50, 30, 13, (3.2, 6.2)), (558, 32, 24, 10, (3.0, 5.6)),
        (594, 18, 18, 7, (2.8, 5.0)), (456, 90, 24, 10, (3.0, 5.4)), (424, 58, 30, 12, (3.2, 5.8)),
        (382, 58, 30, 12, (3.2, 6.2)), (334, 36, 22, 8, (3.0, 5.2)), (356, 84, 18, 7, (2.8, 4.6)),
        (402, 98, 16, 6, (2.6, 4.4)), (542, 74, 20, 8, (2.8, 4.8)), (506, 90, 16, 6, (2.8, 4.6)),
        (466, 38, 22, 8, (3.0, 5.2)), (574, 46, 16, 6, (2.6, 4.4)), (612, 28, 14, 5, (2.6, 4.2)),
    ]
    colors = ["#FCE7FF", "#F5B8FF", "#E879F9", "#E040FB", "#C026D3", "#A855F7", "#8B3DF0"]
    for (ccx, ccy, rad, cnt, (r0, r1)) in clusters:
        for _ in range(cnt):
            ang = rnd.uniform(0, math.tau)
            rr = rad * math.sqrt(rnd.random())
            fx = ccx + math.cos(ang) * rr * 1.25
            fy = ccy + math.sin(ang) * rr * 0.72
            fr = rnd.uniform(r0, r1)
            col = rnd.choices(colors, [1.4, 2.6, 3.8, 4.2, 3.4, 3.0, 1.6])[0]
            blossoms.append(flower(fx, fy, fr, col, rnd.uniform(0, 72), rnd.uniform(0.72, 0.96)))
    for _ in range(46):
        ccx, ccy, rad, cnt, _r = rnd.choice(clusters)
        ang = rnd.uniform(0, math.tau)
        rr = rad * rnd.uniform(0.6, 1.5)
        bx, by = ccx + math.cos(ang) * rr * 1.25, ccy + math.sin(ang) * rr * 0.72
        blossoms.append(circle(bx, by, rnd.uniform(0.7, 1.7), fill=rnd.choice(["#FCE7FF", "#F0ABFC", "#C084FC"]), opacity=rnd.uniform(0.45, 0.9)))
    out.append(f'<use href="#bnBlossoms" filter="url(#{c.ensure_blur(5)})" opacity="0.55"/>')
    out.append(f'<g id="bnBlossoms">{"".join(blossoms)}</g>')

    # drifting petals across the scene (a few cross toward the text zone)
    fly = [(640, 48, 4.2, "#F0ABFC", 30, 0.82), (656, 62, 3.0, "#E040FB", 110, 0.7),
           (566, 104, 3.4, "#E879F9", 65, 0.65), (534, 44, 2.8, "#F5B8FF", 140, 0.62),
           (418, 126, 3.2, "#C026D3", 80, 0.55), (454, 26, 2.8, "#F0ABFC", 140, 0.6),
           (682, 36, 3.0, "#E879F9", 105, 0.55), (734, 26, 2.8, "#F5B8FF", 20, 0.55),
           (604, 152, 2.8, "#A855F7", 70, 0.5), (790, 44, 2.4, "#E040FB", 12, 0.45),
           (648, 176, 2.8, "#8B3DF0", 55, 0.5), (476, 150, 2.4, "#C084FC", 35, 0.45),
           (398, 20, 2.2, "#F0ABFC", 200, 0.5), (528, 120, 2.2, "#E879F9", 100, 0.45)]
    for (fx, fy, fr, col, rot, op) in fly:
        out.append(petal(fx, fy, fr, col, rot, op))
    return out


# ---------------------------------------------------------------------------
# character (sourced & graded cut-out, embedded as WebP data URI)
# ---------------------------------------------------------------------------
KUNOICHI = dict(x=662, y=-6, w=182, h=332)


def build_character(c: Canvas):
    out = []
    ch = KUNOICHI
    # coloured halo behind her
    halo = c.radgrad("bnCharHalo", [(0, "#C084FC", 0.5), (0.5, VIOLET_DEEP, 0.24), (1, BG, 0)], 0.5, 0.5, 0.5)
    out.append(ellipse(ch["x"] + ch["w"] * 0.52, 128, 132, 150, fill=halo))

    # thin HUD arcs framing the head (behind the character)
    hx, hy = ch["x"] + ch["w"] * 0.42, 106
    arcs = [
        circle(hx, hy, 96, fill="none", stroke=CYAN, sw=1.1, opacity=0.42, extra=' stroke-dasharray="52 20 8 24" transform="rotate(-64 %d %d)"' % (hx, hy)),
        circle(hx, hy, 112, fill="none", stroke=VIOLET, sw=1.0, opacity=0.36, extra=' stroke-dasharray="3 9"'),
        path(f"M {n(hx + 78)} {n(hy - 72)} l 10 -12 M {n(hx + 88)} {n(hy - 58)} l 14 -6", stroke=MAGENTA, sw=1.8, opacity=0.75),
        circle(hx + 112, hy - 92, 2.6, fill=CYAN, opacity=0.9),
    ]
    out.append(glow(c, "".join(arcs[:2]), 2.4, 0.45))
    out.append("".join(arcs))

    uri = data_uri("kunoichi.webp", "image/webp")
    out.append(f'<image href="{uri}" x="{ch["x"]}" y="{ch["y"]}" width="{ch["w"]}" height="{ch["h"]}" preserveAspectRatio="xMidYMid meet"/>')

    # integrate: bottom fade into the dark base + faint scanline texture over her
    c.d('<linearGradient id="bnCharFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#08090D" stop-opacity="0"/><stop offset="0.62" stop-color="#08090D" stop-opacity="0.22"/><stop offset="1" stop-color="#08090D" stop-opacity="0.97"/></linearGradient>')
    out.append(rect(560, 150, 286, 116, fill="url(#bnCharFade)"))
    # subtle duotone light leaks on top of the art for cohesion
    c.d('<radialGradient id="bnLeak1" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#E040FB" stop-opacity="0.26"/><stop offset="1" stop-color="#E040FB" stop-opacity="0"/></radialGradient>')
    c.d('<radialGradient id="bnLeak2" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#00F5FF" stop-opacity="0.16"/><stop offset="1" stop-color="#00F5FF" stop-opacity="0"/></radialGradient>')
    out.append(ellipse(812, 48, 96, 82, fill="url(#bnLeak1)"))
    out.append(ellipse(664, 178, 78, 70, fill="url(#bnLeak2)"))
    return out


# ---------------------------------------------------------------------------
# UI chrome + typography
# ---------------------------------------------------------------------------
def draw_segments(c: Canvas, x, y, segs, font, size, ls=0.0, gap=0.0, fallback=()):
    """segs = [(text, fill), (gap, None), ...] -> svg for a line of coloured spans."""
    parts = []
    for text, fill in segs:
        if fill is None:
            x += float(text) + gap
            continue
        parts.append(c.text(font, x, y, text, size, fill, ls=ls, fallback=fallback))
        x += text_width(font, text, size, ls, fallback)
    return "".join(parts)


def build_text_and_chrome(c: Canvas):
    out = []

    # left readability fade (above art, below text)
    c.d('<linearGradient id="bnLeftFade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#08090D" stop-opacity="0.99"/><stop offset="0.8" stop-color="#08090D" stop-opacity="0.97"/><stop offset="0.89" stop-color="#08090D" stop-opacity="0.8"/><stop offset="0.965" stop-color="#08090D" stop-opacity="0.18"/><stop offset="1" stop-color="#08090D" stop-opacity="0"/></linearGradient>')
    out.append(rect(0, 0, 566, H, fill="url(#bnLeftFade)"))
    c.d('<linearGradient id="bnBottomFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06070B" stop-opacity="0"/><stop offset="1" stop-color="#06070B" stop-opacity="0.9"/></linearGradient>')
    out.append(rect(0, 222, W, 44, fill="url(#bnBottomFade)"))

    # ---------------- terminal prompt: whoami ----------------
    px, py = 42, 39
    segs = [("luna@research", TEXT), (":", DIM), ("~", VIOLET), ("$", GREEN), (" whoami", CYAN)]
    prompt = draw_segments(c, px, py, segs, STM, 15.2, ls=0.35)
    x_end = px + sum(text_width(STM, s, 15.2, 0.35) for s, _ in segs)
    cur = rect(x_end + 5, py - 12.6, 9.2, 15.2, 1.8, fill=GREEN)
    out.append(glow(c, prompt, 2.0, 0.32))
    out.append(glow(c, cur, 3.4, 0.85))

    # ---------------- HUD micro strip ----------------
    hy = 63
    hud = []
    hud.append(c.text(STM, 42, hy, "SEC.INTERFACE // NODE.01", 8.8, "#7C86A2", ls=1.7))
    hud_l = c.lingrad("bnHudL", [(0, VIOLET, 0.75), (0.6, CYAN, 0.42), (1, VIOLET, 0.0)], 0, 0, 1, 0)
    hud.append(rect(208, 59.4, 250, 1.0, fill=hud_l))
    for tx in (232, 292, 392, 446):
        hud.append(line(tx, 56.4, tx, 63.4, VIOLET, 1.0, 0.55, cap="butt"))
    hud.append(circle(478, 59.9, 2.6, fill=GREEN))
    hud.append(c.text(STM, 486, hy, "ONLINE", 8.8, GREEN, ls=1.7))
    out.append(glow(c, hud[-2], 2.4, 0.8))
    out.append("".join(hud))

    # ---------------- title ----------------
    title_text = "LUNA FERREIRA REGES"
    tsize, tls = 68.0, 1.2
    nat_w = text_width(RUSSO, title_text, tsize, tls)
    sx = 500.0 / nat_w
    base_x, base_y = 38.0, 126.0

    def tstack(fill=None, dx=0.0, dy=0.0):
        raw = c.text(RUSSO, 0, 0, title_text, tsize, fill, ls=tls)
        return g(raw, f"matrix({n(sx)} 0 0 1 {n(base_x + dx)} {n(base_y + dy)})")

    c.d('<linearGradient id="bnTitleGrad" x1="0" y1="78" x2="0" y2="127" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#FCF8FF"/><stop offset="0.26" stop-color="#E4CDFF"/>'
        '<stop offset="0.54" stop-color="#C084FC"/><stop offset="0.78" stop-color="#A855F7"/>'
        '<stop offset="1" stop-color="#7A2BE6"/></linearGradient>')
    c.d('<clipPath id="bnTitleClip"><rect x="34" y="76" width="522" height="54"/></clipPath>')
    main_inner = f'<g fill="url(#bnTitleGrad)">{tstack(None)}</g>'
    # chromatic ghosts + extrusion
    ghosts = (
        g(tstack(CYAN), "translate(-2.6 0)", opacity=0.6)
        + g(tstack(MAGENTA), "translate(2.6 0)", opacity=0.6)
    )
    exts = "".join(
        tstack(col, dx, dy)
        for dx, dy, col in [(1.0, 1.0, "#5B21B6"), (2.4, 2.4, "#361478"), (4.0, 4.0, "#180A3A")]
    )
    out.append(glow(c, main_inner, 6.0, 0.42))
    out.append(ghosts)
    out.append(exts)
    out.append(main_inner)
    # glitch slices
    c.d('<clipPath id="bnSlice1"><rect x="32" y="98.6" width="530" height="2.2"/></clipPath>')
    c.d('<clipPath id="bnSlice2"><rect x="32" y="109.2" width="530" height="1.5"/></clipPath>')
    c.d('<clipPath id="bnSlice3"><rect x="32" y="86.4" width="530" height="1.2"/></clipPath>')
    slices = []
    for dx, clip in [(4.0, "bnSlice1"), (-3.2, "bnSlice2"), (2.4, "bnSlice3")]:
        inner = f'<g fill="url(#bnTitleGrad)">{tstack(None)}</g>'
        slices.append(g(inner, f"translate({n(dx)} 0)", extra=f' clip-path="url(#{clip})"'))
    out.append(g("".join(slices), None, extra=' clip-path="url(#bnTitleClip)"'))
    # dark cuts + stray glitch pixels
    for (cx0, cy0, cw) in [(58, 103.2, 34), (292, 92.4, 42), (402, 111.4, 22), (162, 84.2, 20), (246, 115.2, 28)]:
        out.append(rect(cx0, cy0, cw, 1.2, fill=BG, opacity=0.94))
    out.append(rect(544, 97.4, 8, 2.2, fill=CYAN, opacity=0.8))
    out.append(rect(535, 113.0, 6, 2.0, fill=MAGENTA, opacity=0.8))
    out.append(rect(30, 95.4, 5, 2.0, fill=GREEN, opacity=0.75))
    out.append(rect(492, 84.2, 8, 2.0, fill=ORANGE, opacity=0.85))

    # ---------------- hairline under title ----------------
    rule = (
        path("M 42 141.6 H 430 l 6 2.8 H 548", stroke=VIOLET, sw=1.25, opacity=0.65, join="miter", cap="butt")
        + rect(42, 140.2, 26, 2.8, 1.2, fill=MAGENTA, opacity=0.95)
        + path("M 556 144.4 l 3.6 -3.6 3.6 3.6 -3.6 3.6 Z", fill=CYAN, opacity=0.85)
        + rect(270, 143.6, 40, 1.0, fill=CYAN, opacity=0.45)
    )
    out.append(glow(c, rule, 2.4, 0.42))

    # ---------------- subtitle: WEB / API SECURITY RESEARCH ----------------
    ssize, sls = 21.3, 2.5
    w1 = text_width(STM, "WEB / API", ssize, sls)
    w2 = text_width(STM, "SECURITY RESEARCH", ssize, sls)
    x1 = 42
    x2 = x1 + w1 + 15
    sub_a = c.text(STM, x1, 173.2, "WEB / API", ssize, CYAN, ls=sls)
    sub_b = c.text(STM, x2, 173.2, "SECURITY RESEARCH", ssize, GREEN, ls=sls)
    out.append(glow(c, sub_a, 3.4, 0.5))
    out.append(glow(c, sub_b, 3.4, 0.5))
    # thin baseline accents
    out.append(rect(x1, 179.6, w1 - sls, 1.4, 0.7, fill=CYAN, opacity=0.45))
    out.append(rect(x2, 179.6, w2 - sls, 1.4, 0.7, fill=GREEN, opacity=0.4))

    # ---------------- subcategories ----------------
    t3size, t3ls = 13.4, 1.9
    y3 = 199.5
    w3 = text_width(STM, "APPLICATION SECURITY", t3size, t3ls)
    w4 = text_width(STM, "OFFENSIVE SECURITY", t3size, t3ls)
    xa = 43
    sep_cx = xa + w3 + 17
    xb = sep_cx + 17
    t3a = c.text(STM, xa, y3, "APPLICATION SECURITY", t3size, ORANGE, ls=t3ls)
    t3b = c.text(STM, xb, y3, "OFFENSIVE SECURITY", t3size, ORANGE, ls=t3ls)
    sep = path(f"M {n(sep_cx)} {n(y3 - 8.6)} l 4.6 4.6 -4.6 4.6 -4.6 -4.6 Z", fill=MAGENTA)
    out.append(glow(c, t3a, 2.4, 0.4))
    out.append(glow(c, t3b, 2.4, 0.4))
    out.append(glow(c, sep, 2.6, 0.7))

    # ---------------- bottom row: hazard stripes + circuit line ----------------
    stripes = []
    for i in range(5):
        x0 = 42 + i * 15.5
        col = MAGENTA if i == 4 else VIOLET
        stripes.append(path(f"M {n(x0)} 246.5 L {n(x0 + 8)} 231.5 L {n(x0 + 16.5)} 231.5 L {n(x0 + 8.5)} 246.5 Z", fill=col, opacity=0.9 if i < 4 else 0.95))
    out.append(glow(c, "".join(stripes), 3.0, 0.45))
    circ_d = "M 140 238.4 H 372 l 6 3.0 H 552"
    circ = path(circ_d, stroke=VIOLET, sw=1.15, opacity=0.58, join="miter", cap="butt")
    nodes = (
        circle(140, 238.4, 2.2, fill=VIOLET) + circle(250, 238.4, 2.0, fill=CYAN, opacity=0.9)
        + circle(372, 238.4, 2.2, fill=MAGENTA) + circle(548, 241.4, 2.2, fill=VIOLET)
        + path("M 530 241.4 h -14", stroke=CYAN, sw=2.2, opacity=0.8)
    )
    out.append(glow(c, circ, 2.2, 0.4))
    out.append(circ)
    out.append(nodes)
    out.append(c.text(STM, 140, 232.2, "// SYS.READY", 7.8, "#7C86A2", ls=1.6))
    out.append(c.text(STM, 480, 232.2, "0x7F3A", 7.8, "#7C86A2", ls=1.6))

    # ---------------- frame / HUD chrome ----------------
    out.append(rect(8.5, 8.5, W - 17, H - 17, fill="none", stroke=VIOLET, sw=1.0, opacity=0.24))
    br = []
    br.append(path("M 16 56 V 24 Q 16 16 24 16 H 64", stroke=CYAN, sw=2.0, opacity=0.9, join="round"))
    br.append(path("M 16 212 V 242 Q 16 250 24 250 H 58", stroke=VIOLET, sw=1.6, opacity=0.6, join="round"))
    br.append(path("M 830 208 V 242 Q 830 250 822 250 H 782", stroke=MAGENTA, sw=2.0, opacity=0.85, join="round"))
    br.append(path("M 782 16 H 822 Q 830 16 830 24 V 42", stroke=VIOLET, sw=1.3, opacity=0.5, join="round"))
    br.append(rect(13.4, 13.4, 5, 5, 1, fill=MAGENTA, opacity=0.9))
    br.append(rect(827.4, 249.6, 5, 2.2, 1, fill=CYAN, opacity=0.85))
    out.append(glow(c, "".join(br[:1] + br[2:3]), 2.6, 0.45))
    out.append("".join(br))
    # top/bottom registration ticks
    ticks = []
    for tx in (318, 330, 342, 354):
        ticks.append(rect(tx, 8.2, 4, 1.8, fill=ORANGE if tx == 354 else VIOLET, opacity=0.8))
    for tx in (492, 504, 516, 528):
        ticks.append(rect(tx, 256, 4, 1.8, fill=CYAN, opacity=0.6))
    out.append("".join(ticks))
    return out


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------
def build_banner() -> Canvas:
    c = Canvas(W, H, "Luna Ferreira Reges — Web / API Security Research")
    scene = build_scene(c)
    char = build_character(c)
    ui = build_text_and_chrome(c)
    c.add(*scene)
    c.add(*char)
    c.add(*ui)
    # global scanline texture + final outer border
    c.d('<pattern id="bnScan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.1" fill="#A855F7" opacity="0.055"/></pattern>')
    c.add(rect(0, 0, W, H, fill="url(#bnScan)"))
    c.add(rect(0.5, 0.5, W - 1, H - 1, fill="none", stroke="#221C38", sw=1))
    c.add("</g>")
    return c


if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(ART), "..", "assets"), exist_ok=True)
    build_banner().save("banner.svg")
    print("banner built")
