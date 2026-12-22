"""svgkit.py - tiny SVG toolkit used by build.py.

Everything is plain vector: text is converted to glyph outlines so the
rendered result is identical on every browser / OS (SVG files loaded through
<img> cannot load external fonts, and GitHub sanitises inline SVG/style).

Coordinates use a 846px wide design canvas, which is the width of the GitHub
profile README column on desktop (>= 1280px viewport).
"""

from __future__ import annotations

import os
from html import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "tools", "fonts")
ASSETS = os.path.join(ROOT, "assets")

# --- reference palette (section 2 of the brief) ---------------------------
BG = "#090A0D"
PURPLE = "#B78AFF"
GREEN = "#43F59A"
ORANGE = "#FFAA55"
TEXT = "#E5E1EA"
MUTED = "#96909F"

# derived tones (kept inside the same palette family)
BG_CARD = "#0B0C12"
PURPLE_HI = "#DCC6FF"
PURPLE_MID = "#9A63FF"
PURPLE_DEEP = "#6A35E0"
PURPLE_DARK = "#3A1E73"
INKD = "#140B26"
DIM = "#6B6676"
LINE = "#262832"
GREEN_DIM = "#1C6B4A"
ORANGE_DIM = "#7A4A1D"

W = 846  # design canvas width


def n(v: float) -> str:
    """Compact number formatting for SVG attributes."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ---------------------------------------------------------------------------
# Fonts -> outlines
# ---------------------------------------------------------------------------
class Font:
    def __init__(self, key: str, filename: str):
        self.key = key
        self.tt = TTFont(os.path.join(FONT_DIR, filename))
        self.upm = self.tt["head"].unitsPerEm
        self.cmap = self.tt.getBestCmap()
        self.gs = self.tt.getGlyphSet()
        self.hmtx = self.tt["hmtx"]
        self.idx = 0

    def has(self, ch: str) -> bool:
        return ord(ch) in self.cmap

    def advance(self, ch: str) -> float:
        return self.hmtx[self.cmap[ord(ch)]][0] / self.upm

    def path(self, ch: str) -> str:
        gname = self.cmap[ord(ch)]
        pen = SVGPathPen(self.gs, ntos=n)
        self.gs[gname].draw(pen)
        return pen.getCommands()


FONTS: dict[str, Font] = {}


def _load_fonts():
    specs = [
        ("stm", "ShareTechMono-Regular.ttf"),
        ("jbm", "JetBrainsMono-Regular.ttf"),
        ("jbm_m", "JetBrainsMono-Medium.ttf"),
        ("jbm_b", "JetBrainsMono-Bold.ttf"),
        ("chakra", "ChakraPetch-Bold.ttf"),
        ("chakra_s", "ChakraPetch-SemiBold.ttf"),
        ("goldman", "Goldman-Bold.ttf"),
        ("cjk", "NotoSansJP-Subset-Bold.ttf"),
        ("russo", "RussoOne-Regular.ttf"),
    ]
    for i, (key, fn) in enumerate(specs):
        f = Font(key, fn)
        f.idx = i
        FONTS[key] = f


_load_fonts()
STM = FONTS["stm"]
JBM = FONTS["jbm"]
JBM_M = FONTS["jbm_m"]
JBM_B = FONTS["jbm_b"]
CHAKRA = FONTS["chakra"]
CHAKRA_S = FONTS["chakra_s"]
GOLDMAN = FONTS["goldman"]
CJK = FONTS["cjk"]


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
        self.w = w
        self.h = h
        self.title = title
        self.desc = desc
        self.out: list[str] = []
        self.defs: list[str] = []
        self.glyphs: dict[str, tuple[Font, str]] = {}
        self._has: set[str] = set()
        self._id = 0

    # -- plumbing ----------------------------------------------------------
    def add(self, *parts: str) -> None:
        self.out.extend(parts)

    def d(self, s: str) -> None:
        """Register a def (deduplicated by id if it contains id="...")."""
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
        self,
        font: Font,
        x: float,
        y: float,
        s: str,
        size: float,
        fill: str | None = TEXT,
        ls: float = 0.0,
        anchor: str = "start",
        opacity: float | None = None,
        fallback=(),
        attrs: str = "",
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
            adv = f.advance(ch) * size
            if ch != " " and f.has(ch):
                gid = f"g{f.idx}_{ord(ch):x}"
                if gid not in self.glyphs:
                    self.glyphs[gid] = (f, ch)
                sc = size / f.upm
                parts.append(f'<use href="#{gid}" transform="matrix({n(sc)} 0 0 -{n(sc)} {n(cx)} {n(y)})"/>')
            cx += adv + ls
        op = f' opacity="{n(opacity)}"' if opacity is not None else ""
        fl = f' fill="{fill}"' if fill is not None else ""
        return f'<g{fl}{op}{attrs}>{"".join(parts)}</g>'

    def span_width(self, font: Font, s: str, size: float, ls: float = 0.0, fallback=()) -> float:
        return text_width(font, s, size, ls, fallback)

    # -- render ------------------------------------------------------------
    def render(self) -> str:
        gdefs = "".join(f'<path id="{gid}" d="{f.path(ch)}"/>' for gid, (f, ch) in self.glyphs.items())
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(self.w)}" height="{n(self.h)}" '
            f'viewBox="0 0 {n(self.w)} {n(self.h)}" role="img" aria-label="{escape(self.title, quote=True)}">'
            f"<title>{escape(self.title)}</title>"
            + (f"<desc>{escape(self.desc)}</desc>" if self.desc else "")
            + f"<defs>{gdefs}{''.join(self.defs)}</defs>{''.join(self.out)}</svg>"
        )
        return svg

    def save(self, filename: str) -> str:
        path = os.path.join(ASSETS, filename)
        os.makedirs(ASSETS, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.render() + "\n")
        return path


# ---------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------
def glow(c: Canvas, content: str, sd: float = 3.0, opacity: float = 0.6) -> str:
    """Blurred copy of `content` behind the crisp copy."""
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
    """Place icon artwork drawn on a 24x24 grid."""
    s = size / view
    return f'<g transform="translate({n(x)} {n(y)}) scale({n(s)})">{content}</g>'


def card(c: Canvas, x, y, w, h, color, *, r=10, tone=0.16, border=0.62, glow_op=0.42, base=BG_CARD, sw=1.4):
    """Neon terminal card: dark fill, tinted gradient, glowing border."""
    gid = c.lingrad(
        c.new_id("cg"),
        [(0, color, tone), (0.42, color, 0.045), (1, color, 0.0)],
        0, 0, 1, 1, "objectBoundingBox",
    )
    out = [rect(x, y, w, h, r, fill=base)]
    out.append(rect(x, y, w, h, r, fill=gid))
    # soft outer glow of the border
    out.append(
        rect(x, y, w, h, r, fill="none", stroke=color, sw=sw + 0.6, opacity=glow_op,
             extra=f' filter="url(#{c.ensure_blur(3)})"')
    )
    # crisp border
    out.append(rect(x, y, w, h, r, fill="none", stroke=color, sw=sw, opacity=border))
    # light inner top edge (neon tube highlight)
    out.append(
        path(f"M {n(x + r + 2)} {n(y + 1)} H {n(x + w - r - 2)}", stroke=color, sw=1.1, opacity=0.55, cap="round")
    )
    return "".join(out)


def section_header(
    c: Canvas,
    num: str,
    title: str,
    x: float,
    y: float,
    x_end: float = 830,
    kind: str = "target",
    size: float = 20.0,
):
    """Neon section header: icon + 'NN // TITLE' + rule line with a notch."""
    color = PURPLE
    icon_art = {"target": ICON_TARGET, "bars": ICON_BARS, "link": ICON_LINK}[kind]
    icon_size = 25 if kind == "target" else 23
    ic = icon(icon_art, x, y + 1, icon_size)
    if kind == "bars":
        ic = icon(icon_art, x - 1, y + 1, 24, view=26)
        ic = f'<g transform="translate({n(x - 2)} {n(y + 1)})">{ic}</g>'
    parts = [glow(c, f'<g color="{color}">{ic}</g>', 2.2, 0.55)]
    label = f"{num} // {title}"
    tx = x + 40
    ty = y + 21.5
    t = c.text(STM, tx, ty, label, size, color, ls=1.9)
    parts.append(glow(c, t, 2.4, 0.5))
    tw = text_width(STM, label, size, 1.9)
    lx = tx + tw + 14
    # rule with an angular kink
    if lx < x_end - 60:
        kx = lx + (x_end - lx) * 0.58
        d = (
            f"M {n(lx)} {n(y + 18.2)} H {n(kx)} l 5 2.4 H {n(x_end - 10)}"
        )
        ln = path(d, stroke=color, sw=1.2, opacity=0.62, join="miter", cap="butt")
        parts.append(glow(c, ln, 2.0, 0.38))
        parts.append(path(f"M {n(x_end - 4)} {n(y + 20.6)} h 4", stroke=color, sw=1.4, opacity=0.75))
    return "".join(parts)


# ---------------------------------------------------------------------------
# Icon library (24x24 grid, stroke = currentColor unless filled)
# ---------------------------------------------------------------------------
ICON_TARGET = (
    '<circle cx="12" cy="12" r="7.4" fill="none" stroke="currentColor" stroke-width="1.9"/>'
    '<circle cx="12" cy="12" r="2.7" fill="none" stroke="currentColor" stroke-width="1.9"/>'
    '<circle cx="12" cy="12" r="0.9" fill="currentColor"/>'
    '<path d="M12 0.8v3.8M12 19.4v3.8M0.8 12h3.8M19.4 12h3.8" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'
)

ICON_BARS = (
    '<rect x="1" y="15" width="4.6" height="10" rx="0.8" fill="currentColor"/>'
    '<rect x="8.2" y="9" width="4.6" height="16" rx="0.8" fill="currentColor"/>'
    '<rect x="15.4" y="2" width="4.6" height="23" rx="0.8" fill="currentColor"/>'
    '<rect x="22.4" y="12" width="3.6" height="13" rx="0.8" fill="currentColor"/>'
)

ICON_LINK = (
    '<path d="M10.6 13.4a4.2 4.2 0 0 0 5.9 0l3.6-3.6a4.2 4.2 0 0 0-5.9-5.9l-1.6 1.6" '
    'fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/>'
    '<path d="M13.4 10.6a4.2 4.2 0 0 0-5.9 0l-3.6 3.6a4.2 4.2 0 0 0 5.9 5.9l1.6-1.6" '
    'fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/>'
)

ICON_SHIELD = (
    '<path d="M12 1.8 20.4 5v6.2c0 5.3-3.4 9.2-8.4 11.1C7 20.4 3.6 16.5 3.6 11.2V5L12 1.8z" '
    'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/>'
    '<path d="M8.1 11.9l2.7 2.7 5.2-5.5" fill="none" stroke="currentColor" stroke-width="2.2" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
)

ICON_SHIELD_FILLED = (
    '<path d="M12 1.6 20.6 4.9v6.4c0 5.4-3.5 9.4-8.6 11.3C6.9 20.7 3.4 16.7 3.4 11.3V4.9L12 1.6z" '
    'fill="currentColor" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/>'
    '<path d="M8 11.7l2.8 2.8 5.4-5.7" fill="none" stroke="#0B0C12" stroke-width="2.5" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
)

ICON_CODE = (
    '<path d="M8.4 6.6 3 12l5.4 5.4M15.6 6.6 21 12l-5.4 5.4M13.6 4.6l-3.2 14.8" fill="none" '
    'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
)

ICON_LOCK = (
    '<rect x="5" y="10.6" width="14" height="10.6" rx="2.4" fill="currentColor"/>'
    '<path d="M8.2 10.6V7.9a3.8 3.8 0 0 1 7.6 0v2.7" fill="none" stroke="currentColor" stroke-width="2.3" '
    'stroke-linecap="round"/>'
    '<circle cx="12" cy="15.6" r="1.5" fill="#0B0C12"/><rect x="11.2" y="15.8" width="1.6" height="3.2" rx="0.8" fill="#0B0C12"/>'
)

ICON_FLASK = (
    '<path d="M8.8 2.8h6.4M9.8 2.8v5.4L4.7 18.1a2.2 2.2 0 0 0 1.9 3.1h10.8a2.2 2.2 0 0 0 1.9-3.1L14.2 8.2V2.8" '
    'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M7.1 15.2h9.8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>'
    '<circle cx="10.6" cy="18.2" r="1.05" fill="currentColor"/><circle cx="13.8" cy="19.1" r="0.75" fill="currentColor"/>'
)

ICON_TERMINAL = (
    '<rect x="2.2" y="3.4" width="19.6" height="17.2" rx="2.2" fill="none" stroke="currentColor" stroke-width="2"/>'
    '<path d="M6.6 9.2l3.2 2.8-3.2 2.8M12.2 15h5.2" fill="none" stroke="currentColor" stroke-width="2.1" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
)

ICON_DOC = (
    '<path d="M5.2 2.4h9.2l4.4 4.4v14.8H5.2z" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round"/>'
    '<path d="M14.2 2.6v4.4h4.4M8.2 11h7.6M8.2 14.4h7.6M8.2 17.8h5" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
)

ICON_ARROW = (
    '<path d="M3.5 12h16.5M13.8 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.3" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
)

ICON_GLOBE = (
    '<circle cx="12" cy="12" r="9.4" fill="none" stroke="currentColor" stroke-width="1.9"/>'
    '<path d="M2.6 12h18.8M12 2.6c3 2.6 4.4 5.8 4.4 9.4s-1.4 6.8-4.4 9.4M12 2.6c-3 2.6-4.4 5.8-4.4 9.4s1.4 6.8 4.4 9.4" '
    'fill="none" stroke="currentColor" stroke-width="1.7"/>'
    '<path d="M4.6 6.8c2.2 1.3 4.6 2 7.4 2s5.2-.7 7.4-2M4.6 17.2c2.2-1.3 4.6-2 7.4-2s5.2.7 7.4 2" '
    'fill="none" stroke="currentColor" stroke-width="1.6"/>'
)

ICON_GEAR = (
    '<path d="M10.3 1.6h3.4l.6 2.7 1.6.7 2.4-1.4 2.4 2.4-1.4 2.4.7 1.6 2.7.6v3.4l-2.7.6-.7 1.6 1.4 2.4-2.4 2.4-2.4-1.4-1.6.7-.6 2.7h-3.4l-.6-2.7-1.6-.7-2.4 1.4-2.4-2.4 1.4-2.4-.7-1.6-2.7-.6v-3.4l2.7-.6.7-1.6-1.4-2.4 2.4-2.4 2.4 1.4 1.6-.7z" '
    'fill="currentColor"/>'
    '<circle cx="12" cy="12" r="3.3" fill="#0B0C12"/>'
)

ICON_WRENCH = (
    '<path d="M21.4 6.6a5.6 5.6 0 0 1-7.3 5.3l-8.2 8.2a2.6 2.6 0 0 1-3.7-3.7l8.2-8.2a5.6 5.6 0 0 1 7.4-7.2l-3.1 3.1.5 2.7 2.7.5 3.2-3.2c.2.8.3 1.6.3 2.5z" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'
)

ICON_NINJA = (
    '<circle cx="12" cy="12" r="10.8" fill="currentColor"/>'
    '<path d="M5 14.5c.6-5.6 3.2-9.2 7-9.2s6.4 3.6 7 9.2c-1.6-1.3-3-2-4.4-2.2L12 10.2l-2.6 2.1c-1.4.2-2.8.9-4.4 2.2z" fill="#0B0C12"/>'
    '<path d="M7.4 13.4c1.4.6 2.9.9 4.6.9s3.2-.3 4.6-.9" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/>'
)

ICON_CHECK_CIRCLE = (
    '<circle cx="12" cy="12" r="9.6" fill="none" stroke="currentColor" stroke-width="2"/>'
    '<path d="M7.6 12.2l3 3 5.8-6.2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
)

ICON_LINKEDIN = (
    '<rect x="1.4" y="1.4" width="21.2" height="21.2" rx="3.2" fill="currentColor"/>'
    '<path d="M6.7 9.4h3.1v9.8H6.7zM8.25 5.1a1.85 1.85 0 1 1 0 3.7 1.85 1.85 0 0 1 0-3.7zM11.8 9.4h3v1.4c.5-.9 1.7-1.7 3.4-1.7 2.6 0 3.6 1.6 3.6 4.3v5.8h-3.1v-5.2c0-1.5-.5-2.4-1.7-2.4-1.3 0-2.1.9-2.1 2.5v5.1h-3.1z" fill="#0B0C12"/>'
)

BRAND_VIEW = 24


def brand(name: str, x: float, y: float, size: float, fill: str) -> str:
    """Simple Icons path rendered on a 24x24 grid."""
    from brand_icons import ICONS

    _, d = ICONS[name]
    return icon(path(d, fill=fill), x, y, size, view=BRAND_VIEW)


def tile(x: float, y: float, size: float, art: str, fill="#12131C", rx=None, stroke="#FFFFFF", stroke_op=0.08) -> str:
    r = size * 0.22 if rx is None else rx
    return (
        rect(x, y, size, size, r, fill=fill)
        + rect(x, y, size, size, r, fill="none", stroke=stroke, sw=1, opacity=stroke_op)
        + art
    )
