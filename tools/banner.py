"""banner.py - builds assets/banner.svg (846x228 hero banner).

The illustration (moon, pagoda, sakura, cyberpunk hacker, katana) is pure
vector artwork authored for this profile. Text is rendered as outlines so the
banner looks identical everywhere.
"""

from __future__ import annotations

import math
import random

from svgkit import (
    BG, CJK, FONTS, GREEN, MUTED, ORANGE, PURPLE, STM, Canvas, circle, ellipse, g,
    glow, line, n, path, rect, text_width,
)

W, H = 846, 228


# ---------------------------------------------------------------------------
# small geometry helpers
# ---------------------------------------------------------------------------
def petal(cx, cy, r, color, rot=0.0, op=0.9):
    """One sakura petal (teardrop) with a notch at the tip."""
    d = (
        f"M 0 {-r} C {r * 0.62} {-r * 0.85} {r * 0.78} {-r * 0.1} {r * 0.34} {r * 0.52} "
        f"L 0 {r * 0.86} L {-r * 0.34} {r * 0.52} C {-r * 0.78} {-r * 0.1} {-r * 0.62} {-r * 0.85} 0 {-r} Z"
    )
    return g(path(d, fill=color), f"translate({n(cx)} {n(cy)}) rotate({n(rot)})", opacity=op)


def flower(cx, cy, r, color, rot=0.0, op=0.92, center="#FFE1F5"):
    parts = []
    for i in range(5):
        parts.append(petal(cx, cy, r, color, rot + i * 72, op))
    parts.append(circle(cx, cy, max(0.8, r * 0.24), fill=center, opacity=min(1, op + 0.05)))
    return "".join(parts)


def roof_d(cx, hw, yr, ye):
    """Sweeping pagoda roof, curved eaves with upturned tips."""
    return (
        f"M {n(cx - hw)} {n(ye - 3)} "
        f"C {n(cx - hw * 0.72)} {n(ye + 1.5)} {n(cx - hw * 0.52)} {n(ye + 1)} {n(cx - hw * 0.40)} {n(yr + 2)} "
        f"L {n(cx - hw * 0.27)} {n(yr)} L {n(cx + hw * 0.27)} {n(yr)} L {n(cx + hw * 0.40)} {n(yr + 2)} "
        f"C {n(cx + hw * 0.52)} {n(ye + 1)} {n(cx + hw * 0.72)} {n(ye + 1.5)} {n(cx + hw)} {n(ye - 3)} "
        f"L {n(cx + hw * 0.86)} {n(ye + 4.4)} L {n(cx - hw * 0.86)} {n(ye + 4.4)} Z"
    )


# ---------------------------------------------------------------------------
# backdrop: skyline, moon, pagoda, sakura
# ---------------------------------------------------------------------------
def build_backdrop(c: Canvas):
    # --- gradient / glow defs ---
    g_bg = c.lingrad("bnBg", [(0, "#0A0B12"), (0.55, BG), (1, "#07080D")], 0, 0, 0, 1)
    haze = c.radgrad("bnHaze", [(0, "#7B3FE4", 0.42), (0.55, "#4B1FA8", 0.2), (1, "#090A0D", 0)], 0.5, 0.5, 0.5)
    haze2 = c.radgrad("bnHaze2", [(0, "#B78AFF", 0.26), (0.6, "#5B21B6", 0.1), (1, "#090A0D", 0)], 0.5, 0.5, 0.5)
    moon_halo = c.radgrad("bnMoonHalo", [(0, "#D8B4FE", 0.75), (0.38, "#A855F7", 0.42), (0.7, "#6D28D9", 0.14), (1, "#090A0D", 0)], 0.5, 0.5, 0.5)
    # moon disc: highlight offset toward the top-left (userSpaceOnUse coordinates)
    c.d(
        '<radialGradient id="bnMoonDisc" cx="598" cy="80" r="80" fx="583" fy="61" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#FBF3FF"/><stop offset="0.24" stop-color="#ECD2FF"/>'
        '<stop offset="0.5" stop-color="#C48DFF"/><stop offset="0.76" stop-color="#9650F5"/>'
        '<stop offset="1" stop-color="#6828D4"/></radialGradient>'
    )
    c.d('<clipPath id="bnClip"><rect x="0" y="0" width="846" height="228"/></clipPath>')
    c.d('<clipPath id="bnMoonClip"><circle cx="604" cy="82" r="62"/></clipPath>')

    out = ['<g clip-path="url(#bnClip)">']
    out.append(rect(0, 0, W, H, fill=g_bg))
    # right-side atmosphere
    out.append(ellipse(640, 96, 330, 210, fill=haze))
    out.append(ellipse(790, 150, 190, 190, fill=haze2))

    # --- distant skyline ---
    rnd = random.Random(7)
    sky = []
    x = 452
    while x < 840:
        bw = rnd.choice([14, 18, 22, 26, 32])
        bh = rnd.randint(34, 108) if 520 < x < 760 else rnd.randint(24, 70)
        top = 222 - bh
        col = rnd.choice(["#120B24", "#150D2A", "#0F0A1E"])
        sky.append(rect(x, top, bw, bh + 8, fill=col, opacity=0.92))
        # roof antenna / ledges
        if rnd.random() < 0.35:
            sky.append(rect(x + bw * 0.3, top - 6, bw * 0.4, 6, fill=col, opacity=0.92))
        if rnd.random() < 0.3:
            sky.append(line(x + bw * 0.5, top - 6, x + bw * 0.5, top - 16, "#2A1C4C", 1.2, 0.9))
        # windows
        cols = max(1, int(bw // 6))
        rows = int(bh // 7)
        for cc in range(cols):
            for rr in range(rows):
                if rnd.random() < 0.22:
                    wx = x + 2.5 + cc * (bw - 5) / max(1, cols)
                    wy = top + 4 + rr * 7
                    colw = rnd.choices([PURPLE, "#E4C7FF", GREEN, ORANGE], [7, 5, 1, 1.3])[0]
                    sky.append(rect(wx, wy, 1.8, 2.6, fill=colw, opacity=rnd.uniform(0.2, 0.75)))
        x += bw + rnd.choice([1, 2, 3, 5])
    out.append(g("".join(sky), opacity=0.9))

    # ground haze line
    out.append(rect(0, 208, W, 22, fill="url(#bnGround)", opacity=0.9))
    c.d('<linearGradient id="bnGround" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A0714" stop-opacity="0"/><stop offset="0.55" stop-color="#0B0716"/><stop offset="1" stop-color="#08070D"/></linearGradient>')

    # --- moon ---
    out.append(circle(604, 82, 118, fill=moon_halo))
    out.append(circle(604, 82, 62, fill="url(#bnMoonDisc)"))
    craters = [
        (584, 62, 11, 8, -20, 0.16), (606, 52, 7, 5, 15, 0.13), (622, 76, 13, 10, -10, 0.2),
        (590, 92, 15, 11, 25, 0.17), (612, 104, 9, 7, 0, 0.16), (632, 100, 5, 4, 10, 0.14),
        (574, 80, 6, 5, 0, 0.12), (600, 72, 4, 3, 30, 0.1), (640, 62, 6, 5, -15, 0.12),
    ]
    cr = []
    for (cx, cy, rx, ry, rot, op) in craters:
        cr.append(ellipse(cx, cy, rx, ry, fill="#5B1FB8", opacity=op, extra=f' transform="rotate({rot} {cx} {cy})"'))
        cr.append(ellipse(cx - 1.2, cy - 1.4, rx * 0.7, ry * 0.55, fill="#F3E2FF", opacity=op * 0.32, extra=f' transform="rotate({rot} {cx} {cy})"'))
    out.append(f'<g clip-path="url(#bnMoonClip)">{"".join(cr)}</g>')
    out.append(circle(604, 82, 62, fill="none", stroke="#F0DCFF", sw=1.4, opacity=0.6))
    out.append(circle(604, 82, 62, fill="none", stroke=PURPLE, sw=4, opacity=0.28, extra=f' filter="url(#{c.ensure_blur(6)})"'))

    # --- pagoda silhouette ---
    cx = 572
    pag = []
    # spire
    pag.append(line(cx, 58, cx, 100, "#0C0719", 2.6, cap="round"))
    for yy, hw in [(66, 3.2), (72, 4.6), (78, 6), (84, 7.4), (90, 9)]:
        pag.append(line(cx - hw, yy, cx + hw, yy, "#0C0719", 2.1, cap="round"))
    pag.append(circle(cx, 56.5, 2.6, fill="#0C0719"))
    tiers = [
        # (ridge y, eave y, roof half width, body bottom y, body half width)
        (95, 108, 28, 121, 12.5),
        (117, 131, 37, 146, 17),
        (141, 156, 46, 173, 22.5),
        (167, 183, 56, 208, 29),
    ]
    for i, (yr, ye, hw, by, bw) in enumerate(tiers):
        # body
        pag.append(rect(cx - bw, ye + 2, bw * 2, by - ye - 2, fill="#0C0719"))
        # roof
        pag.append(path(roof_d(cx, hw, yr, ye), fill="#0D081B"))
        # eave underside shade
        pag.append(rect(cx - hw * 0.86, ye + 2.2, hw * 1.72, 2.4, fill="#1B1038", opacity=0.9))
        # window slits
        wy = ye + 5.5
        wh = min(7.5, by - wy - 1.5)
        k = 3 if i < 3 else 5
        span = bw * 2 - 7
        for j in range(k):
            wx = cx - bw + 4.2 + j * (span / max(1, k - 1)) - 1.0
            lit = (i, j) not in [(0, 1), (2, 0), (3, 2)]
            colw = "#D9A0FF" if lit else "#3C2166"
            pag.append(rect(wx, wy, 2.2, wh, fill=colw, opacity=0.95 if lit else 0.7))
            if lit:
                pag.append(rect(wx - 0.6, wy - 0.6, 3.4, wh + 1.2, fill="#C36BFF", opacity=0.28, extra=f' filter="url(#{c.ensure_blur(2)})"'))
        # small orange lantern accent on tier 3
        if i == 2:
            pag.append(circle(cx + bw + 2.5, ye + 6, 2.1, fill=ORANGE, opacity=0.9))
            pag.append(circle(cx + bw + 2.5, ye + 6, 5, fill=ORANGE, opacity=0.35, extra=f' filter="url(#{c.ensure_blur(2.5)})"'))
    # base + steps
    pag.append(rect(cx - 38, 205, 76, 5, fill="#0C0719"))
    pag.append(rect(cx - 30, 210, 60, 4, fill="#0B0617"))
    pag.append(rect(cx - 22, 214, 44, 14, fill="#0A0614"))
    out.append(g("".join(pag)))
    # roof rim highlights
    rims = []
    for (yr, ye, hw, by, bw) in tiers:
        rims.append(path(
            f"M {n(cx - hw)} {n(ye - 3)} C {n(cx - hw * 0.72)} {n(ye + 1.5)} {n(cx - hw * 0.52)} {n(ye + 1)} {n(cx - hw * 0.40)} {n(yr + 2)} L {n(cx - hw * 0.27)} {n(yr)}",
            stroke="#A072F2", sw=1.0, opacity=0.62,
        ))
        rims.append(path(
            f"M {n(cx + hw * 0.27)} {n(yr)} L {n(cx + hw * 0.40)} {n(yr + 2)} C {n(cx + hw * 0.52)} {n(ye + 1)} {n(cx + hw * 0.72)} {n(ye + 1.5)} {n(cx + hw)} {n(ye - 3)}",
            stroke="#D6B4FF", sw=1.0, opacity=0.5,
        ))
        rims.append(line(cx - bw, ye + 2.6, cx - bw, by - 1, "#6A45C0", 1.0, 0.45))
    out.append("".join(rims))

    # --- sakura tree (trunk + branches) ---
    trunk_fill = "#130B24"
    trunks = [
        # main trunk rising from the bottom-left toward the crown
        "M 424 232 C 432 204 440 178 450 152 C 458 128 470 106 492 88 L 503 95 C 484 110 472 130 465 152 C 457 180 452 204 450 232 Z",
        # left branch arching over the top-left
        "M 460 142 C 438 120 410 100 382 82 C 362 69 346 52 334 34 L 341 30 C 356 48 374 62 394 74 C 424 92 448 112 470 130 Z",
        # right branch reaching over the moon crown
        "M 480 106 C 500 88 526 72 550 58 C 566 49 580 37 590 22 L 597 26 C 586 42 572 55 556 64 C 532 78 506 94 488 112 Z",
        # lower-left twig
        "M 452 150 C 436 154 418 148 402 136 L 405 130 C 420 140 436 144 450 140 Z",
        "M 470 124 C 458 110 450 94 446 72 L 452 70 C 456 90 464 104 476 116 Z",
        "M 520 86 C 528 72 538 60 552 46 L 557 50 C 544 62 534 76 528 90 Z",
        "M 392 88 C 386 74 384 62 386 48 L 392 48 C 390 62 392 74 398 86 Z",
    ]
    tree = [path(d, fill=trunk_fill) for d in trunks]
    # trunk rim/highlights
    tree.append(path("M 426 230 C 434 202 442 176 451 152 C 459 128 472 107 493 90", stroke="#7C4BDD", sw=1.4, opacity=0.65))
    tree.append(path("M 337 33 C 354 50 372 64 393 75 C 420 91 444 110 466 132", stroke="#9C70F0", sw=1.1, opacity=0.55))
    tree.append(path("M 484 104 C 504 86 528 72 552 58 C 566 50 580 38 590 24", stroke="#B78AFF", sw=1.1, opacity=0.5))
    out.append("".join(tree))

    # --- blossoms ---
    # soft glow beds behind the clusters
    beds = [(486, 66, 62, 40), (392, 60, 56, 34), (552, 34, 42, 26), (462, 96, 32, 26), (590, 18, 26, 18)]
    for (bx, by, brx, bry) in beds:
        out.append(ellipse(bx, by, brx, bry, fill="#9A43F8", opacity=0.22, extra=f' filter="url(#{c.ensure_blur(16)})"'))
    blossoms = []
    rnd = random.Random(21)
    clusters = [
        # (cx, cy, radius, count, flower radius range)
        (486, 62, 34, 16, (3.4, 6.6)), (520, 48, 30, 14, (3.2, 6.2)), (552, 34, 24, 10, (3.0, 5.6)),
        (586, 18, 18, 7, (2.8, 5.0)), (458, 86, 22, 9, (3.0, 5.4)), (432, 56, 28, 12, (3.2, 5.8)),
        (392, 58, 30, 13, (3.2, 6.2)), (350, 34, 22, 9, (3.0, 5.2)), (368, 78, 18, 7, (2.8, 4.6)),
        (408, 92, 16, 6, (2.6, 4.4)), (540, 68, 20, 8, (2.8, 4.8)), (504, 80, 16, 6, (2.8, 4.6)),
        (470, 40, 22, 8, (3.0, 5.2)), (506, 24, 20, 8, (2.8, 5.0)), (410, 34, 18, 6, (2.8, 4.8)),
        (574, 44, 16, 6, (2.6, 4.4)),
    ]
    colors = ["#F8D2FF", "#EA9DFF", "#D46DFF", "#B44AF8", "#8E2EE2"]
    for (ccx, ccy, rad, cnt, (r0, r1)) in clusters:
        for _ in range(cnt):
            ang = rnd.uniform(0, math.tau)
            rr = rad * math.sqrt(rnd.random())
            fx = ccx + math.cos(ang) * rr * 1.25
            fy = ccy + math.sin(ang) * rr * 0.72
            fr = rnd.uniform(r0, r1)
            col = rnd.choices(colors, [1.6, 3.6, 4.6, 4.0, 2.4])[0]
            blossoms.append(flower(fx, fy, fr, col, rnd.uniform(0, 72), rnd.uniform(0.72, 0.96)))
    # tiny buds / sparkles
    for _ in range(46):
        ccx, ccy, rad, cnt, _r = rnd.choice(clusters)
        ang = rnd.uniform(0, math.tau)
        rr = rad * rnd.uniform(0.6, 1.5)
        bx, by = ccx + math.cos(ang) * rr * 1.25, ccy + math.sin(ang) * rr * 0.72
        blossoms.append(circle(bx, by, rnd.uniform(0.7, 1.7), fill=rnd.choice(["#F3D6FF", "#C58CFF", "#9B5BF5"]), opacity=rnd.uniform(0.4, 0.85)))
    out.append("".join(blossoms))
    # a handful of drifting petals near the canopy & across the scene
    fly = [(628, 44, 4.2, "#D9A6FF", 30, 0.8), (642, 58, 3.0, "#B974FF", 110, 0.7),
           (560, 96, 3.4, "#C58CFF", 65, 0.62), (520, 118, 2.6, "#D9A6FF", 20, 0.5),
           (414, 118, 3.2, "#B974FF", 80, 0.55), (446, 22, 2.8, "#E2B8FF", 140, 0.6),
           (668, 122, 3.4, "#D9A6FF", 30, 0.55), (786, 58, 3.0, "#C58CFF", 105, 0.5),
           (742, 162, 3.2, "#B974FF", 55, 0.45), (704, 28, 2.6, "#E7C4FF", 175, 0.55),
           (806, 122, 2.4, "#D9A6FF", 12, 0.45), (644, 178, 2.8, "#9B5BF5", 70, 0.5)]
    for (fx, fy, fr, col, rot, op) in fly:
        out.append(petal(fx, fy, fr, col, rot, op))
    return out


# ---------------------------------------------------------------------------
# character
# ---------------------------------------------------------------------------
def build_character(c: Canvas):
    out = []
    # back-light halo so the figure sits inside the scene
    out.append(ellipse(716, 118, 142, 122, fill="url(#bnCharGlow)"))
    c.d(
        '<radialGradient id="bnCharGlow" cx="0.5" cy="0.5" r="0.5">'
        '<stop offset="0" stop-color="#B78AFF" stop-opacity="0.42"/>'
        '<stop offset="0.55" stop-color="#7B3FE4" stop-opacity="0.2"/>'
        '<stop offset="1" stop-color="#090A0D" stop-opacity="0"/></radialGradient>'
    )

    # ---------------- katana (behind torso) ----------------
    kat = []
    kat.append('<g transform="translate(826 14) rotate(20)">')
    # scabbard running down behind the back
    kat.append(rect(-6.2, 93, 12.4, 180, 3.2, fill="#090612"))
    kat.append(rect(-6.2, 96, 2.2, 110, 1, fill="#3A2466", opacity=0.85))
    # tsuba (guard)
    kat.append(rect(-17, 86, 34, 9, 3.8, fill="#171029", stroke="#B78AFF", sw=1.5))
    kat.append(rect(-12, 88, 24, 1.8, 0.9, fill="#E9D5FF", opacity=0.6))
    # handle wrap
    kat.append(rect(-7.8, -3, 15.6, 90, 3.6, fill="#0D0818", stroke="#7A52D6", sw=1.2))
    c.d('<linearGradient id="bnKatGrad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B78AFF" stop-opacity="0.34"/><stop offset="0.4" stop-color="#B78AFF" stop-opacity="0"/><stop offset="1" stop-color="#140C26" stop-opacity="0.85"/></linearGradient>')
    kat.append(rect(-7.8, -3, 15.6, 90, 3.6, fill="url(#bnKatGrad)"))
    # kashira (pommel)
    kat.append(rect(-8.6, -7, 17.2, 12, 3.6, fill="#1D1236", stroke="#B78AFF", sw=1.3))
    kat.append(rect(-5, -4, 10, 2.4, 1.2, fill="#D9BCFF", opacity=0.8))
    # diamond wrap pattern (ito): solid alternating lozenges with dark gaps
    for i in range(7):
        y0 = 7 + i * 11.0
        kat.append(path(f"M 0 {n(y0)} L 7.8 {n(y0 + 5.5)} L 0 {n(y0 + 11)} L -7.8 {n(y0 + 5.5)} Z", fill="#0D0818"))
        kat.append(path(f"M 0 {n(y0 + 1.6)} L 6.0 {n(y0 + 5.5)} L 0 {n(y0 + 9.4)} L -6.0 {n(y0 + 5.5)} Z", fill="#C59CFF" if i % 2 == 0 else "#8B5BE8", opacity=0.95))
    kat.append(line(-6.2, -2, -6.2, 85, "#F1DEFF", 1.1, 0.65))
    kat.append(line(6.6, 2, 6.6, 84, "#2B1A50", 1.4, 0.9))
    kat.append("</g>")
    # halo glow behind the handle
    out.append(f'<use href="#bnKatana" filter="url(#{c.ensure_blur(5)})" opacity="0.45"/>')
    out.append(f'<g id="bnKatana">{"".join(kat)}</g>')

    # ---------------- torso / coat ----------------
    c.d('<linearGradient id="bnCoat" x1="0.15" y1="0" x2="0.75" y2="1"><stop offset="0" stop-color="#1C1436"/><stop offset="0.32" stop-color="#110C22"/><stop offset="0.72" stop-color="#090713"/><stop offset="1" stop-color="#050409"/></linearGradient>')
    coat_d = (
        "M 584 230 C 594 206 612 184 638 166 C 652 156 666 150 680 144 L 692 154 "
        "C 704 162 722 164 740 158 C 756 148 768 136 780 128 L 804 132 "
        "C 820 140 834 154 846 174 L 846 232 Z"
    )
    out.append(path(coat_d, fill="url(#bnCoat)"))
    # coat fold shapes (lighter planes + dark creases)
    folds = [
        ("M 646 166 C 634 180 626 200 622 224 L 648 228 C 650 206 656 186 668 170 Z", "#181027", 0.85),
        ("M 690 162 C 704 178 712 200 712 228 L 744 228 C 740 204 730 180 712 160 Z", "#151026", 0.8),
        ("M 768 140 C 790 152 812 176 826 214 L 846 214 L 846 178 C 832 158 814 142 792 132 Z", "#130E22", 0.9),
        ("M 708 164 C 742 170 772 170 800 152 C 778 160 744 160 712 156 Z", "#06050B", 0.9),
    ]
    for d, col, op in folds:
        out.append(path(d, fill=col, opacity=op))
    crease = []
    crease_specs = [
        ("M 632 176 C 622 192 616 208 612 226", 1.6, 0.5),
        ("M 660 162 C 650 180 644 202 642 226", 1.2, 0.38),
        ("M 682 160 C 696 178 704 200 706 226", 1.5, 0.5),
        ("M 718 168 C 736 182 746 202 750 226", 1.3, 0.45),
        ("M 760 148 C 778 158 794 176 804 200", 1.4, 0.48),
        ("M 800 136 C 818 148 832 166 842 190", 1.2, 0.4),
        ("M 690 174 C 676 186 668 204 666 224", 1.0, 0.3),
    ]
    for d, sw, op in crease_specs:
        crease.append(path(d, stroke="#7E58D8", sw=sw, opacity=op))
    crease.append(path("M 672 156 C 666 180 660 200 652 224", stroke="#040308", sw=2.2, opacity=0.7))
    crease.append(path("M 736 168 C 752 186 760 206 762 226", stroke="#040308", sw=2.2, opacity=0.65))
    crease.append(path("M 792 146 C 808 160 822 180 830 204", stroke="#040308", sw=2.0, opacity=0.6))
    out.append("".join(crease))
    # purple rim light on the leading shoulder / arm
    rim = (
        path("M 584 230 C 594 206 612 184 638 166 C 652 156 666 150 680 144", stroke="#C79BFF", sw=2.2, opacity=0.9)
        + path("M 640 167 C 628 182 618 202 612 224", stroke=PURPLE, sw=1.4, opacity=0.55)
        + path("M 780 128 L 804 132 C 820 140 834 154 846 174", stroke="#8E63E8", sw=1.3, opacity=0.6)
    )
    out.append(glow(c, rim, 3.2, 0.55))

    # high collar wrapping the neck
    collar = (
        path("M 672 146 C 680 134 692 126 706 124 L 730 128 C 744 128 758 126 772 128 L 790 138 C 776 148 760 156 742 160 C 722 164 704 162 690 154 Z", fill="#151028")
        + path("M 690 154 C 706 162 724 164 742 160 C 760 156 776 148 790 138", stroke="#A47BF0", sw=1.4, opacity=0.6)
        + path("M 676 146 C 684 136 694 130 706 127", stroke="#D1B2FF", sw=1.5, opacity=0.72)
        + path("M 718 128 C 730 136 740 142 750 146", stroke="#3B2A63", sw=2.0, opacity=0.8)
    )
    out.append(collar)

    # kanji 夢 on the back
    kx, ky = 694, 207
    kanji = c.text(CJK, kx, ky, "夢", 39, "url(#bnKanji)", ls=0)
    c.d('<linearGradient id="bnKanji" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E4CCFF"/><stop offset="0.55" stop-color="#B78AFF"/><stop offset="1" stop-color="#7E45E8"/></linearGradient>')
    kanji_g = g(glow(c, g(kanji, "rotate(-6 708 190)"), 3.4, 0.6), f"rotate(-6 708 190)")
    out.append(kanji_g)

    # ---------------- hair behind / face / mask ----------------
    # back hair silhouette
    hair_back = (
        "M 650 98 C 642 66 660 32 696 22 C 734 12 770 32 780 66 C 788 96 780 126 760 142 "
        "C 748 152 732 148 720 138 C 704 146 676 140 662 122 C 654 114 651 106 650 98 Z"
    )
    out.append(path(hair_back, fill="#0A0716"))
    # strands on the back silhouette (rim-lit)
    bh = (
        path("M 652 100 C 646 68 662 36 696 25 C 730 15 764 32 776 62", stroke="#8E62E8", sw=1.6, opacity=0.6)
        + path("M 668 126 C 660 112 656 98 656 84", stroke="#C39BFF", sw=1.2, opacity=0.65)
        + path("M 760 140 C 772 126 778 108 778 88", stroke="#6E4BC4", sw=1.3, opacity=0.55)
    )
    out.append(bh)

    # neck
    out.append(path("M 688 126 L 684 150 L 726 160 L 732 132 Z", fill="#7C63A8"))
    out.append(path("M 690 136 C 698 144 712 148 726 146", stroke="#5A4488", sw=2.0, opacity=0.7))

    # face
    c.d('<linearGradient id="bnSkin" x1="0.1" y1="0" x2="0.9" y2="1"><stop offset="0" stop-color="#DCC5F5"/><stop offset="0.5" stop-color="#C3A8E4"/><stop offset="1" stop-color="#8F74BD"/></linearGradient>')
    face_d = (
        "M 702 46 C 682 45 666 58 660 77 C 657 90 660 104 668 116 C 676 128 690 136 704 135 "
        "C 720 134 734 124 740 108 L 742 72 C 734 56 720 46 702 46 Z"
    )
    out.append(path(face_d, fill="url(#bnSkin)"))
    # face shading: temple / cheek / brow shadow
    out.append(path("M 702 46 C 720 46 734 56 742 72 L 740 92 C 730 74 716 62 696 58 Z", fill="#6E5498", opacity=0.55))
    out.append(path("M 660 84 C 658 96 660 108 666 118 C 662 106 662 94 664 84 Z", fill="#6B5296", opacity=0.6))
    # eyeshadow smudge
    out.append(ellipse(683, 88, 13, 5.6, fill="#8B4FE8", opacity=0.42, extra=f' transform="rotate(-6 683 88)" filter="url(#{c.ensure_blur(2.2)})"'))

    # --- left eye (viewer's left, main focus) ---
    eye = []
    # brow
    eye.append(path("M 669 80.5 C 676 76.2 688 76.6 697 81.5", stroke="#20113A", sw=2.3, opacity=0.95))
    eye.append(path("M 671 79.6 C 677 76.6 687 76.9 694 80.2", stroke="#7C5CC0", sw=0.8, opacity=0.6))
    # sclera
    eye.append(path("M 672 90.6 C 678 87.4 688 87.2 695 91.2 C 690 96.6 680 97.6 672 90.6 Z", fill="#EDE2FA"))
    eye.append(path("M 673 90.9 C 678 88.2 687 88 693 91.2 C 688 95.2 680 96 673 90.9 Z", fill="#C9B2E8", opacity=0.5))
    # iris
    c.d('<radialGradient id="bnIris" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#F0DBFF"/><stop offset="0.45" stop-color="#B37BFF"/><stop offset="0.85" stop-color="#6A2BD8"/><stop offset="1" stop-color="#37137A"/></radialGradient>')
    eye.append(circle(684, 92.2, 3.9, fill="url(#bnIris)"))
    eye.append(circle(684, 92.2, 3.9, fill="none", stroke="#2B1158", sw=0.9))
    eye.append(circle(684.1, 92.3, 1.65, fill="#1A0A36"))
    eye.append(circle(682.6, 90.8, 1.15, fill="#FFFFFF", opacity=0.95))
    eye.append(circle(686.3, 93.7, 0.6, fill="#F2D9FF", opacity=0.85))
    # upper lash line + flicks
    eye.append(path("M 669.6 89.4 C 677 85.2 688 85.2 697 91.4 C 689 87.8 679 87.8 672 91.6 Z", fill="#090512"))
    eye.append(path("M 670 89.2 L 664.6 85.2 L 668 90.8 Z", fill="#090512"))
    eye.append(path("M 667.6 91.6 L 663 90.4 L 667 92.8 Z", fill="#090512"))
    eye.append(path("M 696.5 91.4 L 700.6 90.2 L 697.6 92.8 Z", fill="#090512"))
    # lower lash hint
    eye.append(path("M 675 95.2 C 680 97 687 96.6 692 94.2", stroke="#35205C", sw=1.0, opacity=0.8))
    eye.append(path("M 675.6 95.6 C 680 97.1 686 96.8 691 95", stroke="#B78AFF", sw=0.6, opacity=0.45))
    out.append("".join(eye))

    # nose hint above mask
    out.append(path("M 674.5 99.5 C 673 101.5 672.6 103.2 674.2 104.2", stroke="#6B5296", sw=1.1, opacity=0.7))

    # --- hint of the far eyebrow / lash under the fringe ---
    out.append(path("M 705.5 80 C 712 77.4 720 78 726.5 81.4", stroke="#20113A", sw=1.8, opacity=0.75))
    out.append(path("M 705 89.4 C 711 86.6 719 86.6 726 89.6", stroke="#0B0614", sw=1.8, opacity=0.82))

    # --- mask ---
    c.d('<linearGradient id="bnMask" x1="0.1" y1="0" x2="0.85" y2="1"><stop offset="0" stop-color="#211A36"/><stop offset="0.4" stop-color="#100C1D"/><stop offset="1" stop-color="#07050D"/></linearGradient>')
    mask_d = (
        "M 661 102 C 672 99 686 99.6 700 101 C 712 100.4 726 97.6 740 94 L 744 110 "
        "C 744 124 738 136 726 144 C 714 151 696 150 682 142 C 670 134 663 122 661 102 Z"
    )
    out.append(path(mask_d, fill="url(#bnMask)"))
    # mask top seam + sheen
    out.append(path("M 661.5 102 C 672 99.4 686 100 700 101.4 C 712 100.8 726 98 740 94.4", stroke="#8E6AD8", sw=1.4, opacity=0.75))
    out.append(path("M 665 106 C 668 122 676 132 686 139", stroke="#5A4494", sw=1.2, opacity=0.6))
    out.append(path("M 678 104 C 676 112 676 120 679 128", stroke="#463474", sw=1.2, opacity=0.65))
    out.append(path("M 684 104 C 694 106 704 106 714 103", stroke="#2E2252", sw=1.1, opacity=0.8))
    out.append(path("M 706 108 C 712 118 716 130 712 142", stroke="#2C214E", sw=1.3, opacity=0.7))
    out.append(path("M 664 104 C 662 116 668 130 678 140", stroke="#A47CF2", sw=1.2, opacity=0.5))
    # emblem crest on mask
    em = (
        path("M 698 112 L 705 119 L 698 127 L 691 119 Z", fill="none", stroke="#C59CFF", sw=1.5)
        + path("M 698 115.4 L 702 119 L 698 123.4 L 694 119 Z", fill="#B78AFF")
        + path("M 698 108.8 V 112 M 698 127 V 130.4 M 687.6 119 H 691 M 705 119 H 708.4", stroke="#C59CFF", sw=1.1, opacity=0.8)
    )
    out.append(glow(c, em, 2.4, 0.65))

    # --- front hair / bangs ---
    c.d('<linearGradient id="bnHair" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#241A42"/><stop offset="0.45" stop-color="#100B20"/><stop offset="1" stop-color="#07050E"/></linearGradient>')
    bangs = [
        # top volume
        ("M 660 84 C 658 56 678 32 706 30 C 734 28 758 46 768 72 C 762 60 748 50 732 48 C 708 44 682 54 668 76 Z", "#171029", 1),
        # left temple lock
        ("M 676 48 C 664 62 658 82 660 102 C 663 86 669 74 680 64 Z", "#120C22", 1),
        # left-centre lock sweeping over the brow
        ("M 688 42 C 676 56 671 74 674 92 C 678 78 687 66 700 58 Z", "url(#bnHair)", 1),
        # centre lock between the eyes
        ("M 704 40 C 698 56 702 74 713 88 C 707 72 706 58 714 46 Z", "#150F2A", 1),
        # right lock over the right eye
        ("M 722 42 C 732 58 734 80 726 100 C 740 84 742 60 734 44 Z", "#0F0A1E", 1),
        # outer right lock down the cheek to the shoulder
        ("M 744 46 C 762 64 770 92 764 126 C 774 108 778 80 768 56 Z", "#0D091A", 1),
        ("M 756 58 C 782 80 792 112 786 144 C 796 128 802 100 790 74 Z", "#0B0716", 1),
        # extra strand crossing the forehead
        ("M 730 44 C 722 56 718 70 720 84 C 726 70 734 58 746 52 Z", "#171129", 1),
        # broad lock veiling the far eye
        ("M 716 46 C 720 62 716 78 704 92 C 722 84 734 68 736 50 Z", "#100B1F", 1),
    ]
    for d, col, op in bangs:
        out.append(path(d, fill=col, opacity=op))
    # hair shine strands
    hs = [
        ("M 676 50 C 666 62 662 78 662 94", 1.2, 0.65),
        ("M 692 44 C 682 56 678 70 678 84", 1.1, 0.6),
        ("M 710 42 C 706 56 708 70 716 82", 1.2, 0.7),
        ("M 738 46 C 748 60 752 80 748 98", 1.1, 0.55),
        ("M 758 62 C 772 82 778 108 774 132", 1.2, 0.5),
        ("M 696 50 C 688 60 684 72 684 82", 0.8, 0.5),
        ("M 724 56 C 728 66 728 78 724 88", 0.8, 0.42),
    ]
    for d, sw, op in hs:
        out.append(path(d, stroke="#A98BF2", sw=sw, opacity=op))
    # bright rim on the silhouette's left edge (moon light)
    rim_h = (
        path("M 656 96 C 650 66 666 34 700 24 C 724 17 748 24 764 40", stroke="#DCC2FF", sw=1.8, opacity=0.8)
        + path("M 660 102 C 658 84 664 66 676 54", stroke=PURPLE, sw=1.4, opacity=0.6)
    )
    out.append(glow(c, rim_h, 2.8, 0.5))

    # --- headphones ---
    hp = []
    # headband: filled arc over the crown (outer edge catches the moon light)
    band = (
        "M 749 88 C 758 48 739 13 701 11 C 680 11 662 20 649 35 L 657 41 "
        "C 669 28 684 21 701 21 C 733 23 747 50 740 82 Z"
    )
    hp.append(path(band, fill="#0D0919", stroke="#7E57DC", sw=1.0))
    hp.append(path("M 749 88 C 758 48 739 13 701 11 C 680 11 662 20 649 35", stroke="#B78AFF", sw=1.2, opacity=0.55))
    hp.append(path("M 740 82 C 747 50 733 23 701 21 C 684 21 669 28 657 41", stroke="#8E66E8", sw=0.8, opacity=0.45))
    # band adjuster near the ear cup
    hp.append(rect(742, 76, 10, 16, 3.2, fill="#171029", stroke=PURPLE, sw=1.0, extra=' transform="rotate(-12 747 84)"'))
    # ear cup
    hp.append(
        '<g transform="translate(741 107) rotate(-12)">'
        + rect(-18, -27, 36, 54, 14, fill="#0F0A1D", stroke="#8A62E6", sw=1.7)
        + rect(-13.5, -22, 27, 44, 11, fill="none", stroke=PURPLE, sw=1.2, opacity=0.55)
        + rect(-9, -16, 18, 32, 7.5, fill="#171129", stroke="#C19BFF", sw=1.2, opacity=0.8)
        + ellipse(0, 0, 4.6, 11, fill="none", stroke="#E2CCFF", sw=1.3, opacity=0.85)
        + circle(0, 0, 1.9, fill="#F0DEFF")
        + path("M -13 -21 C -16.5 -12 -16.5 8 -13 19", stroke="#DFC7FF", sw=1.4, opacity=0.65)
        + path("M 11.5 17 C 15.5 12 16.5 4 15.5 -4", stroke="#5A3EA0", sw=1.4, opacity=0.7)
        + "</g>"
    )
    out.append(glow(c, "".join(hp), 2.8, 0.42))

    # --- final foreground touches: petals drifted over the figure ---
    fg = [
        petal(668, 36, 3.2, "#D9A6FF", 28, 0.8), petal(786, 156, 3.4, "#C58CFF", 112, 0.6),
        petal(724, 22, 2.6, "#E7C4FF", 160, 0.65), petal(654, 168, 2.8, "#B974FF", 60, 0.5),
    ]
    out.append("".join(fg))
    return out


# ---------------------------------------------------------------------------
# UI chrome + typography
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------
def build_banner():
    c = Canvas(W, H, "Luna Ferreira Reges — Web / API Security Research")
    backdrop = build_backdrop(c)
    char = build_character(c)
    c.add(*backdrop)
    c.add(*char)
    # chrome + text
    c.d('<linearGradient id="bnLeftFade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#090A0D" stop-opacity="0.99"/><stop offset="0.78" stop-color="#090A0D" stop-opacity="0.96"/><stop offset="0.87" stop-color="#090A0D" stop-opacity="0.74"/><stop offset="0.955" stop-color="#090A0D" stop-opacity="0.16"/><stop offset="1" stop-color="#090A0D" stop-opacity="0"/></linearGradient>')
    c.add(rect(0, 0, 566, H, fill="url(#bnLeftFade)"))
    c.d('<linearGradient id="bnBottomFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07080C" stop-opacity="0"/><stop offset="1" stop-color="#07080C" stop-opacity="0.88"/></linearGradient>')
    c.add(rect(0, 178, W, 50, fill="url(#bnBottomFade)"))
    c.d('<pattern id="bnScan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.2" fill="#B78AFF" opacity="0.045"/></pattern>')
    c.add(rect(0, 0, 560, H, fill="url(#bnScan)"))

    # terminal prompt
    px, py = 44, 42
    segs = [("luna@research", "#EDE7F5"), (":", MUTED), ("~", PURPLE), ("$", GREEN)]
    tx = px
    tparts = []
    for s, col in segs:
        tparts.append(c.text(STM, tx, py, s, 15.5, col, ls=0.3))
        tx += c.span_width(STM, s, 15.5, 0.3)
    cur = rect(tx + 6, py - 12.8, 9, 15.4, 1.8, fill=GREEN)
    c.add(glow(c, "".join(tparts), 2.0, 0.28), glow(c, cur, 3.4, 0.85))

    # title: Russo One, condensed to the reference block width, with gradient + extrusion + glitch
    russo = FONTS["russo"]
    title_text = "LUNA FERREIRA REGES"
    tsize = 62.0
    tls = 1.2
    nat_w = text_width(russo, title_text, tsize, tls)
    sx = 432.0 / nat_w
    base_x, base_y = 42.0, 113.0

    def tstack(fill=None, dx=0.0, dy=0.0):
        raw = c.text(russo, 0, 0, title_text, tsize, fill, ls=tls)
        return g(raw, f"matrix({n(sx)} 0 0 1 {n(base_x + dx)} {n(base_y + dy)})")

    c.d('<linearGradient id="bnTitleGrad" x1="0" y1="76" x2="0" y2="114" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#EAD4FF"/><stop offset="0.3" stop-color="#C698FF"/>'
        '<stop offset="0.64" stop-color="#9E5FFF"/><stop offset="1" stop-color="#7434E8"/></linearGradient>')
    c.d('<clipPath id="bnTitleClip"><rect x="36" y="74" width="452" height="42"/></clipPath>')
    main_inner = f'<g fill="url(#bnTitleGrad)">{tstack(None)}</g>'
    exts = "".join(
        tstack(col, dx, dy)
        for dx, dy, col in [(0.8, 0.8, "#5D31C8"), (1.8, 1.8, "#371883"), (3.0, 3.0, "#1C0D48")]
    )
    c.add(glow(c, main_inner, 5.0, 0.4))
    c.add(exts)
    c.add(main_inner)
    # glitch slices: clipped strips of the title nudged sideways
    c.d('<clipPath id="bnSlice1"><rect x="34" y="97.2" width="454" height="2.0"/></clipPath>')
    c.d('<clipPath id="bnSlice2"><rect x="34" y="105.2" width="454" height="1.3"/></clipPath>')
    c.d('<clipPath id="bnSlice3"><rect x="34" y="82.6" width="454" height="1.2"/></clipPath>')
    slices = []
    for dx, clip in [(3.6, "bnSlice1"), (-2.8, "bnSlice2"), (2.2, "bnSlice3")]:
        inner = f'<g fill="url(#bnTitleGrad)">{tstack(None)}</g>'
        slices.append(g(inner, f"translate({n(dx)} 0)", extra=f' clip-path="url(#{clip})"'))
    c.add(g("".join(slices), None, extra=' clip-path="url(#bnTitleClip)"'))
    # dark cuts + stray pixel fragments for the glitched look
    for (cx0, cy0, cw) in [(62, 101.4, 30), (296, 90.4, 44), (396, 106.4, 20), (156, 80.2, 20), (244, 111.2, 26)]:
        c.add(rect(cx0, cy0, cw, 1.1, fill="#090A0D", opacity=0.92))
    c.add(rect(478, 95.5, 7, 2.1, fill=PURPLE, opacity=0.72))
    c.add(rect(471, 109.6, 5, 1.9, fill=PURPLE, opacity=0.5))
    c.add(rect(35, 101.2, 6, 1.9, fill=GREEN, opacity=0.62))
    c.add(rect(449, 84.2, 8, 1.9, fill=ORANGE, opacity=0.68))

    # subtitle
    sub = "WEB / API SECURITY RESEARCH"
    ssize = 19.6
    sls = 2.35
    sub_g = c.text(STM, 45, 149.5, sub, ssize, GREEN, ls=sls)
    c.add(glow(c, sub_g, 3.2, 0.55))
    # third line
    third = "APPLICATION SECURITY  ·  OFFENSIVE SECURITY"
    tsize3 = 13.4
    tls3 = 1.55
    th_g = c.text(STM, 45, 172.5, third, tsize3, ORANGE, ls=tls3)
    c.add(glow(c, th_g, 2.4, 0.42))

    # ---------------- chrome / frame ----------------
    # diagonal hatch at bottom-left
    stripes = []
    for i in range(4):
        x0 = 18 + i * 17.5
        stripes.append(path(f"M {n(x0)} 217 L {n(x0 + 9)} 202.5 L {n(x0 + 18.5)} 202.5 L {n(x0 + 9.5)} 217 Z", fill=PURPLE))
    c.add(glow(c, "".join(stripes), 3.0, 0.55))
    # bottom circuit line
    bl = (
        path("M 89 217 H 250 L 262 211 H 420 L 432 217 H 610 L 622 211 H 828", stroke=PURPLE, sw=1.2, opacity=0.5, join="miter", cap="butt")
        + path("M 250 217 H 262 L 274 223", stroke=PURPLE, sw=1.1, opacity=0.35, join="miter", cap="butt")
    )
    c.add(bl)
    c.add(rect(828, 210, 3, 2.4, fill=ORANGE, opacity=0.8))
    # corner brackets
    br = []
    br.append(path("M 18 62 V 28 Q 18 18 28 18 H 66", stroke=PURPLE, sw=2.0, opacity=0.9, join="round"))
    br.append(path("M 140 18 H 300", stroke=PURPLE, sw=1.0, opacity=0.28))
    br.append(path("M 780 18 H 818 Q 828 18 828 28 V 52", stroke=PURPLE, sw=1.1, opacity=0.4, join="round"))
    br.append(path("M 18 188 V 196", stroke=PURPLE, sw=2.0, opacity=0.55))
    br.append(rect(16, 16, 3.4, 3.4, fill=GREEN, opacity=0.85))
    br.append(rect(14.6, 64, 7, 2.2, fill=PURPLE, opacity=0.8))
    c.add(glow(c, "".join(br[:2]) + br[3] + br[4], 2.6, 0.45), "".join(br[2:4]))
    # outer frame
    c.add(rect(8, 8, W - 16, H - 16, 9, fill="none", stroke=PURPLE, sw=1.0, opacity=0.26))
    c.add("</g>")
    c.add(rect(0.5, 0.5, W - 1, H - 1, fill="none", stroke="#2A2440", sw=1))
    return c


if __name__ == "__main__":
    build_banner().save("banner.svg")
