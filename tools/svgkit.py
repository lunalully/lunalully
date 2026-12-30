"""svgkit.py — small SVG toolkit used by tools/build.py and tools/banner.py.

Everything is plain vector: text is converted to glyph outlines so the result
looks identical in every browser/OS (SVG files loaded through <img> cannot
fetch external fonts, and GitHub sanitises inline styles/SVG).

Design canvas: 846 px wide = the GitHub profile README column on desktop.
"""

from __future__ import annotations

import os
from html import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "tools", "fonts")
ASSETS = os.path.join(ROOT, "assets")
ART = os.path.join(ROOT, "tools", "art")

# ---------------------------------------------------------------------------
# palette — dark purple / stealth / OPSEC
#   #08060D deep black · #120B1C deep violet · #241336 closed purple
#   #7136A5 primary violet · #A78BC5 lilac · #A09AA8 cold grey · #E8E3ED soft white
# ---------------------------------------------------------------------------
BG = "#08060D"        # deep black
BG2 = "#120B1C"       # dark violet ground
VIOLET = "#7136A5"    # primary violet (accent)
MAGENTA = "#8A5BB0"   # muted orchid (secondary accent)
CYAN = "#A78BC5"      # discreet lilac
GREEN = "#C4ADD9"     # pale lilac (status / micro accents)
ORANGE = "#8E7BA6"    # muted violet-grey
TEXT = "#E8E3ED"      # soft white
MUTED = "#A09AA8"     # cold grey secondary text

# derived tints (same family, no new hues)
VIOLET_HI = "#C9B5E0"
VIOLET_MID = "#8A4DBE"
VIOLET_DEEP = "#4A2370"
VIOLET_DARK = "#241336"
VIOLET_INK = "#120B1C"
MAGENTA_DK = "#3F2556"
CYAN_DK = "#3A3048"
GREEN_DK = "#3A2E4A"
ORANGE_DK = "#352A47"
INK = "#0B0712"
LINE = "#241336"
DIM = "#6D6478"
PANEL = "#120B1C"

W = 846


def n(v: float) -> str:
    """Compact number formatting for SVG attributes."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ---------------------------------------------------------------------------
# Fonts -> outlines
# ---------------------------------------------------------------------------
class Font:
    def __init__(self, key: str, filename: str, idx: int = 0):
        self.key = key
        self.idx = idx
        self.tt = TTFont(os.path.join(FONT_DIR, filename))
        self.upm = self.tt["head"].unitsPerEm
        self.cmap = self.tt.getBestCmap()
        self.gs = self.tt.getGlyphSet()
        self.hmtx = self.tt["hmtx"]

    def has(self, ch: str) -> bool:
        return ord(ch) in self.cmap

    def advance(self, ch: str) -> float:
        return self.hmtx[self.cmap[ord(ch)]][0] / self.upm

    def path(self, ch: str) -> str:
        pen = SVGPathPen(self.gs, ntos=n)
        self.gs[self.cmap[ord(ch)]].draw(pen)
        return pen.getCommands()


FONTS: dict[str, Font] = {}

for _i, (_k, _fn) in enumerate([
    ("stm", "ShareTechMono-Regular.ttf"),
    ("jbm", "JetBrainsMono-Regular.ttf"),
    ("jbm_m", "JetBrainsMono-Medium.ttf"),
    ("jbm_b", "JetBrainsMono-Bold.ttf"),
    ("chakra", "ChakraPetch-Bold.ttf"),
    ("chakra_s", "ChakraPetch-SemiBold.ttf"),
    ("goldman", "Goldman-Bold.ttf"),
    ("cjk", "NotoSansJP-Subset-Bold.ttf"),
    ("russo", "RussoOne-Regular.ttf"),
]):
    FONTS[_k] = Font(_k, _fn, _i)

STM = FONTS["stm"]
JBM = FONTS["jbm"]
JBM_M = FONTS["jbm_m"]
JBM_B = FONTS["jbm_b"]
CHAKRA = FONTS["chakra"]
CHAKRA_S = FONTS["chakra_s"]
GOLDMAN = FONTS["goldman"]
CJK = FONTS["cjk"]
RUSSO = FONTS["russo"]


def text_width(font: Font, s: str, size: float, ls: float = 0.0, fallback=()) -> float:
    chain = (font,) + tuple(fallback)
    w = 0.0
    for ch in s:
        f = next((x for x in chain if x.has(ch)), font)
        w += f.advance(ch) * size + ls
    return w - ls if s else 0.0


# ---------------------------------------------------------------------------
# Canvas
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, w: float, h: float, title: str, desc: str = ""):
        self.w, self.h = w, h
        self.title, self.desc = title, desc
        self.out: list[str] = []
        self.defs: list[str] = []
        self.glyphs: dict[str, tuple[Font, str]] = {}
        self._has: set[str] = set()
        self._id = 0

    def add(self, *parts: str) -> None:
        self.out.extend(parts)

    def d(self, s: str) -> None:
        if ' id="' in s:
            ident = s.split(' id="', 1)[1].split('"', 1)[0]
            if ident in self._has:
                return
            self._has.add(ident)
        self.defs.append(s)

    def new_id(self, prefix: str = "d") -> str:
        self._id += 1
        return f"{prefix}{self._id}"

    def ensure_blur(self, sd: float) -> str:
        key = f"blur{n(sd)}"
        if key not in self._has:
            self._has.add(key)
            self.defs.append(
                f'<filter id="{key}" filterUnits="userSpaceOnUse" x="-200" y="-200" '
                f'width="{n(self.w + 400)}" height="{n(self.h + 400)}">'
                f'<feGaussianBlur stdDeviation="{n(sd)}"/></filter>'
            )
        return key

    # -- paints ------------------------------------------------------------
    def lingrad(self, ident: str, stops, x1=0, y1=0, x2=0, y2=1, units="objectBoundingBox") -> str:
        st = ""
        for off, col, *op in stops:
            s = f'<stop offset="{n(off)}" stop-color="{col}"'
            if op:
                s += f' stop-opacity="{n(op[0])}"'
            st += s + "/>"
        self.d(
            f'<linearGradient id="{ident}" x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" '
            f'gradientUnits="{units}">{st}</linearGradient>'
        )
        return f"url(#{ident})"

    def radgrad(self, ident: str, stops, cx=0.5, cy=0.5, r=0.5, fx=None, fy=None, units="objectBoundingBox") -> str:
        st = ""
        for off, col, *op in stops:
            s = f'<stop offset="{n(off)}" stop-color="{col}"'
            if op:
                s += f' stop-opacity="{n(op[0])}"'
            st += s + "/>"
        extra = ""
        if fx is not None:
            extra += f' fx="{n(fx)}"'
        if fy is not None:
            extra += f' fy="{n(fy)}"'
        self.d(
            f'<radialGradient id="{ident}" cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"{extra} '
            f'gradientUnits="{units}">{st}</radialGradient>'
        )
        return f"url(#{ident})"

    # -- text --------------------------------------------------------------
    def text(
        self, font: Font, x: float, y: float, s: str, size: float, fill: str | None = TEXT,
        ls: float = 0.0, anchor: str = "start", opacity: float | None = None, fallback=(), attrs: str = "",
    ) -> str:
        chain = (font,) + tuple(fallback)
        total = text_width(font, s, size, ls, fallback)
        if anchor == "middle":
            x -= total / 2
        elif anchor == "end":
            x -= total
        parts = []
        cx = x
        for ch in s:
            f = next((q for q in chain if q.has(ch)), font)
            if ch != " " and f.has(ch):
                gid = f"g{f.idx}_{ord(ch):x}"
                if gid not in self.glyphs:
                    self.glyphs[gid] = (f, ch)
                sc = size / f.upm
                parts.append(f'<use href="#{gid}" transform="matrix({n(sc)} 0 0 -{n(sc)} {n(cx)} {n(y)})"/>')
            cx += f.advance(ch) * size + ls
        op = f' opacity="{n(opacity)}"' if opacity is not None else ""
        fl = f' fill="{fill}"' if fill is not None else ""
        return f'<g{fl}{op}{attrs}>{"".join(parts)}</g>'

    def span_width(self, font: Font, s: str, size: float, ls: float = 0.0, fallback=()) -> float:
        return text_width(font, s, size, ls, fallback)

    def render(self) -> str:
        gdefs = "".join(f'<path id="{gid}" d="{f.path(ch)}"/>' for gid, (f, ch) in self.glyphs.items())
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(self.w)}" height="{n(self.h)}" '
            f'viewBox="0 0 {n(self.w)} {n(self.h)}" role="img" aria-label="{escape(self.title, quote=True)}">'
            f"<title>{escape(self.title)}</title>"
            + (f"<desc>{escape(self.desc)}</desc>" if self.desc else "")
            + f"<defs>{gdefs}{''.join(self.defs)}</defs>{''.join(self.out)}</svg>"
        )

    def save(self, filename: str) -> str:
        path = os.path.join(ASSETS, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.render() + "\n")
        return path


# ---------------------------------------------------------------------------
# primitive helpers
# ---------------------------------------------------------------------------
def glow(c: Canvas, content: str, sd: float = 3.0, opacity: float = 0.6) -> str:
    key = c.ensure_blur(sd)
    return f'<g filter="url(#{key})" opacity="{n(opacity)}">{content}</g>{content}'


def rect(x, y, w, h, rx=0, fill="none", stroke="none", sw=1, opacity=None, extra=""):
    op = f' opacity="{n(opacity)}"' if opacity is not None else ""
    st = f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke != "none" else ""
    r = f' rx="{n(rx)}"' if rx else ""
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{r} fill="{fill}"{st}{op}{extra}/>'


def line(x1, y1, x2, y2, stroke, sw=1, opacity=None, cap="round", dash=None, extra=""):
    op = f' opacity="{n(opacity)}"' if opacity is not None else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" '
        f'stroke-width="{n(sw)}" stroke-linecap="{cap}"{op}{da}{extra}/>'
    )


def path(d, fill="none", stroke="none", sw=1, opacity=None, cap="round", join="round", extra=""):
    op = f' opacity="{n(opacity)}"' if opacity is not None else ""
    st = ""
    if stroke != "none":
        st = f' stroke="{stroke}" stroke-width="{n(sw)}" stroke-linecap="{cap}" stroke-linejoin="{join}"'
    return f'<path d="{d}" fill="{fill}"{st}{op}{extra}/>'


def circle(cx, cy, r, fill="none", stroke="none", sw=1, opacity=None, extra=""):
    op = f' opacity="{n(opacity)}"' if opacity is not None else ""
    st = f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke != "none" else ""
    return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{fill}"{st}{op}{extra}/>'


def ellipse(cx, cy, rx, ry, fill="none", stroke="none", sw=1, opacity=None, extra=""):
    op = f' opacity="{n(opacity)}"' if opacity is not None else ""
    st = f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke != "none" else ""
    return f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(rx)}" ry="{n(ry)}" fill="{fill}"{st}{op}{extra}/>'


def g(content, transform=None, opacity=None, extra=""):
    tr = f' transform="{transform}"' if transform else ""
    op = f' opacity="{n(opacity)}"' if opacity is not None else ""
    return f"<g{tr}{op}{extra}>{content}</g>"


def icon(content: str, x: float, y: float, size: float, view: float = 24) -> str:
    s = size / view
    return f'<g transform="translate({n(x)} {n(y)}) scale({n(s)})">{content}</g>'


def chevron_rule(x1, x2, y, color=VIOLET, op=0.55, sw=1.2, kink=0.64, depth=2.2):
    mid = x1 + (x2 - x1) * kink
    return path(f"M {n(x1)} {n(y)} H {n(mid)} l 5 {n(depth)} H {n(x2)}", stroke=color, sw=sw, opacity=op, join="miter", cap="butt")


# ---------------------------------------------------------------------------
# UI atoms
# ---------------------------------------------------------------------------
def chip_frame(c: Canvas, x, y, w, h, r, color, *, fill=BG2, tone=0.16, border=0.7, glow_op=0.34, sw=1.3):
    """Dark rounded chip/panel with tinted gradient, crisp neon border and soft outer glow."""
    gid = c.lingrad(c.new_id("cf"), [(0, color, tone), (0.55, color, 0.05), (1, color, 0.0)], 0, 0, 1, 1)
    out = [
        rect(x, y, w, h, r, fill=fill),
        rect(x, y, w, h, r, fill=gid),
        rect(x, y, w, h, r, fill="none", stroke=color, sw=sw + 0.8, opacity=glow_op, extra=f' filter="url(#{c.ensure_blur(2.6)})"'),
        rect(x, y, w, h, r, fill="none", stroke=color, sw=sw, opacity=border),
    ]
    return "".join(out)


def bgfill(c: Canvas, color=BG):
    c.add(rect(0, 0, c.w, c.h, fill=color))


# ---------------------------------------------------------------------------
# Icon library (24x24 grid, `currentColor`)
# ---------------------------------------------------------------------------
ICON_TARGET = (
    '<circle cx="12" cy="12" r="7.2" fill="none" stroke="currentColor" stroke-width="1.9"/>'
    '<circle cx="12" cy="12" r="2.6" fill="none" stroke="currentColor" stroke-width="1.9"/>'
    '<circle cx="12" cy="12" r="0.9" fill="currentColor"/>'
    '<path d="M12 0.8v3.8M12 19.4v3.8M0.8 12h3.8M19.4 12h3.8" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'
)
ICON_LAYERS = (
    '<path d="M12 2.2 21.5 7 12 11.8 2.5 7 12 2.2z" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/>'
    '<path d="M3.2 12 12 16.4 20.8 12M3.2 16.8 12 21.2l8.8-4.4" fill="none" stroke="currentColor" stroke-width="1.9" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
)
ICON_CPU = (
    '<rect x="6" y="6" width="12" height="12" rx="1.6" fill="none" stroke="currentColor" stroke-width="1.9"/>'
    '<rect x="9.6" y="9.6" width="4.8" height="4.8" rx="0.8" fill="currentColor"/>'
    '<path d="M9 2.4v3.4M15 2.4v3.4M9 18.2v3.4M15 18.2v3.4M2.4 9h3.4M2.4 15h3.4M18.2 9h3.4M18.2 15h3.4" '
    'stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'
)
ICON_CODE = (
    '<path d="M8.4 6.6 3 12l5.4 5.4M15.6 6.6 21 12l-5.4 5.4M13.6 4.6l-3.2 14.8" fill="none" '
    'stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
)
ICON_DOC = (
    '<path d="M5.2 2.4h9.2l4.4 4.4v14.8H5.2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'
    '<path d="M14.2 2.6v4.4h4.4M8.2 11h7.6M8.2 14.4h7.6M8.2 17.8h5" fill="none" stroke="currentColor" '
    'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
)
ICON_BARS = (
    '<rect x="2" y="14.5" width="4.4" height="8" rx="0.8" fill="currentColor"/>'
    '<rect x="8.6" y="9.5" width="4.4" height="13" rx="0.8" fill="currentColor"/>'
    '<rect x="15.2" y="4.5" width="4.4" height="18" rx="0.8" fill="currentColor"/>'
    '<path d="M2.4 9.6 10 7.2l4.4 2.2 6.4-4.6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
)
ICON_UPLINK = (
    '<path d="M12 19V5M6.4 10.4 12 4.8l5.6 5.6" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M4 15.5v3.2A1.3 1.3 0 0 0 5.3 20h13.4a1.3 1.3 0 0 0 1.3-1.3v-3.2" fill="none" stroke="currentColor" '
    'stroke-width="1.9" stroke-linecap="round"/>'
)
ICON_GLOBE = (
    '<circle cx="12" cy="12" r="9.3" fill="none" stroke="currentColor" stroke-width="1.9"/>'
    '<path d="M2.7 12h18.6M12 2.7c3 2.6 4.4 5.8 4.4 9.3s-1.4 6.7-4.4 9.3M12 2.7c-3 2.6-4.4 5.8-4.4 9.3s1.4 6.7 4.4 9.3" '
    'fill="none" stroke="currentColor" stroke-width="1.6"/>'
    '<path d="M4.7 6.8c2.2 1.3 4.5 2 7.3 2s5.1-.7 7.3-2M4.7 17.2c2.2-1.3 4.5-2 7.3-2s5.1.7 7.3 2" fill="none" stroke="currentColor" stroke-width="1.5"/>'
)
ICON_API = (
    '<path d="M8.2 3.6H6.8A2.6 2.6 0 0 0 4.2 6.2v3.1c0 1.6-.7 2.5-2.2 2.7 1.5.2 2.2 1.1 2.2 2.7v3.1a2.6 2.6 0 0 0 2.6 2.6h1.4" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'
    '<path d="M15.8 3.6h1.4A2.6 2.6 0 0 1 19.8 6.2v3.1c0 1.6.7 2.5 2.2 2.7-1.5.2-2.2 1.1-2.2 2.7v3.1a2.6 2.6 0 0 1-2.6 2.6h-1.4" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'
    '<circle cx="12" cy="12" r="1.7" fill="currentColor"/>'
)
ICON_SHIELD = (
    '<path d="M12 1.8 20.4 5v6.2c0 5.3-3.4 9.2-8.4 11.1C7 20.4 3.6 16.5 3.6 11.2V5L12 1.8z" '
    'fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round"/>'
    '<path d="M8.1 11.9l2.7 2.7 5.2-5.5" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
)
ICON_TERMINAL = (
    '<rect x="2.2" y="3.6" width="19.6" height="16.8" rx="2.2" fill="none" stroke="currentColor" stroke-width="2"/>'
    '<path d="M6.6 9.2l3.2 2.8-3.2 2.8M12.2 15h5.2" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
)
ICON_WRENCH = (
    '<path d="M21.4 6.6a5.6 5.6 0 0 1-7.3 5.3l-8.2 8.2a2.6 2.6 0 0 1-3.7-3.7l8.2-8.2a5.6 5.6 0 0 1 7.4-7.2l-3.1 3.1.5 2.7 2.7.5 3.2-3.2c.2.8.3 1.6.3 2.5z" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'
)
ICON_NINJA = (
    '<path d="M12 2.4 20.2 5.4v6.1c0 5.1-3.3 8.9-8.2 10.9C7.1 20.4 3.8 16.6 3.8 11.5V5.4L12 2.4z" fill="currentColor"/>'
    '<path d="M6.4 13.6c.5-4.3 2.6-7.1 5.6-7.1s5.1 2.8 5.6 7.1c-1.3-1-2.4-1.5-3.6-1.7L12 10.2l-2 1.7c-1.2.2-2.3.7-3.6 1.7z" fill="#08060D"/>'
    '<path d="M8.3 12.7c1.2.5 2.4.7 3.7.7s2.5-.2 3.7-.7" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"/>'
)
ICON_ARROW = (
    '<path d="M3.5 12h16.5M13.8 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>'
)
ICON_GITHUB = (
    '<path fill="currentColor" d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>'
)
ICON_LINKEDIN = (
    '<rect x="2" y="2" width="20" height="20" rx="3.2" fill="currentColor"/>'
    '<path d="M6.9 9.6h2.9v9H6.9zM8.35 5.5a1.7 1.7 0 1 1 0 3.4 1.7 1.7 0 0 1 0-3.4zM11.6 9.6h2.8v1.3c.5-.8 1.6-1.6 3.2-1.6 2.4 0 3.4 1.5 3.4 4.1v5.2h-2.9v-4.7c0-1.4-.5-2.3-1.6-2.3-1.2 0-2 .8-2 2.3v4.7h-2.9z" fill="#08060D"/>'
)
