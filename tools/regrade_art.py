#!/usr/bin/env python3
"""regrade_art.py — re-grade the committed raster art to the dark-purple
stealth palette (#08060D / #120B1C / #241336 / #7136A5 / #A78BC5 / #E8E3ED).

Dev-only helper (needs Pillow + numpy). It works on the already-processed
files in tools/art/, so the original sources / rembg are not required:

    python3 tools/regrade_art.py            # all assets
    python3 tools/regrade_art.py kunoichi   # one of: kunoichi samurai field feed
    python3 tools/regrade_art.py --restore  # reset tools/art files from git HEAD

Outputs (overwritten in place):
    tools/art/kunoichi.webp   duotone purple cut-out (hero banner)
    tools/art/samurai.webp    duotone purple cut-out (field composite helper)
    tools/art/field-art.webp  duotone purple 2x field-notes composite
    tools/art/live-feed.gif   purple-graded loop with rebuilt HUD chrome

Run once on pre-regrade art; running it twice would double-grade the
rasters. `--restore` resets the four art files from git HEAD (the currently
committed versions are already in the purple stealth grade).
"""
from __future__ import annotations

import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art")
FONT = os.path.join(HERE, "fonts", "ShareTechMono-Regular.ttf")

# Palette (dark purple / stealth)
BG = (8, 6, 13)          # #08060D
BG2 = (18, 11, 28)       # #120B1C
PANEL = (36, 19, 54)     # #241336
VIOLET = (113, 54, 165)  # #7136A5
LILAC = (167, 139, 197)  # #A78BC5
GRAY = (160, 154, 168)   # #A09AA8
TEXT = (232, 227, 237)   # #E8E3ED

RAMP = [
    (0.00, BG),
    (0.16, BG2),
    (0.36, PANEL),
    (0.58, (62, 30, 94)),
    (0.76, VIOLET),
    (0.90, LILAC),
    (1.00, TEXT),
]

FEED_W, FEED_H = 464, 292
IN_X, IN_Y, IN_W, IN_H = 20, 42, 424, 239


def _lut() -> np.ndarray:
    xs = np.linspace(0.0, 1.0, 1024)
    stops = np.array([s[0] for s in RAMP])
    cols = np.array([s[1] for s in RAMP], dtype=np.float32)
    return np.stack([np.interp(xs, stops, cols[:, i]) for i in range(3)], axis=-1)


LUT = _lut()


def duotone(rgb: np.ndarray, gamma: float = 1.0, hi: float = 1.0) -> np.ndarray:
    """Map luminance through the purple ramp (soft duotone, no remaining hues)."""
    arr = rgb.astype(np.float32) / 255.0
    lum = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    lum = np.clip(lum, 0.0, 1.0) ** gamma
    lum = np.clip(lum * hi, 0.0, 1.0)
    return np.clip(LUT[(lum * 1023).astype(np.int32)], 0, 255).astype(np.uint8)


def grade_rgba(path: str, out_path: str, gamma: float, hi: float, height: int | None = None) -> None:
    im = Image.open(path).convert("RGBA")
    if height and im.height != height:
        im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    arr = np.asarray(im)
    rgb = duotone(arr[..., :3], gamma=gamma, hi=hi)
    out = np.dstack([rgb, arr[..., 3]])
    Image.fromarray(out, "RGBA").save(out_path, "WEBP", quality=90, method=6, exact=True)
    print(f"{os.path.basename(out_path)}: {im.size} {os.path.getsize(out_path) / 1024:.1f} KB")


def grade_rgb(path: str, out_path: str, gamma: float, hi: float) -> None:
    im = Image.open(path).convert("RGB")
    rgb = duotone(np.asarray(im), gamma=gamma, hi=hi)
    Image.fromarray(rgb, "RGB").save(out_path, "WEBP", quality=88, method=6)
    print(f"{os.path.basename(out_path)}: {im.size} {os.path.getsize(out_path) / 1024:.1f} KB")


def make_kunoichi() -> None:
    grade_rgba(os.path.join(ART, "kunoichi.webp"), os.path.join(ART, "kunoichi.webp"), gamma=1.2, hi=1.15)


def make_samurai() -> None:
    grade_rgba(os.path.join(ART, "samurai.webp"), os.path.join(ART, "samurai.webp"), gamma=0.55, hi=1.5)


def make_field() -> None:
    grade_rgb(os.path.join(ART, "field-art.webp"), os.path.join(ART, "field-art.webp"), gamma=0.55, hi=1.5)


# ---------------------------------------------------------------------------
# live-feed.gif: crop the animated art out of the legacy panel, regrade it,
# rebuild a clean purple HUD around it.
# ---------------------------------------------------------------------------
def build_feed_chrome() -> Image.Image:
    c = Image.new("RGB", (FEED_W, FEED_H), BG)
    d = ImageDraw.Draw(c, "RGBA")
    f11 = ImageFont.truetype(FONT, 11)
    f8 = ImageFont.truetype(FONT, 8)
    # top bar
    d.ellipse((20, 15, 25, 20), fill=LILAC + (255,))
    d.text((33, 11), "LIVE FEED // OPERATOR", font=f11, fill=TEXT + (255,))
    d.text((33, 24), "github.com/lunalully", font=f8, fill=GRAY + (255,))
    d.ellipse((390, 15, 395, 20), fill=VIOLET + (255,))
    d.text((402, 11), "REC", font=f11, fill=LILAC + (255,))
    d.text((444, 24), "STREAM 01", font=f8, fill=GRAY + (255,), anchor="ra")
    # separator with notch
    d.line((20, 36, 300, 36), fill=VIOLET + (170,), width=1)
    d.line((310, 36, 444, 36), fill=VIOLET + (90,), width=1)
    d.polygon([(305, 33), (308, 36), (305, 39), (302, 36)], fill=LILAC + (230,))
    # bottom strip
    d.text((20, 283), ">_ 0x7F // FEED.STABLE", font=f8, fill=GRAY + (255,))
    d.text((444, 283), "29F · 90MS · LOOP", font=f8, fill=GRAY + (255,), anchor="ra")
    # outer border
    d.rectangle((0, 0, FEED_W - 1, FEED_H - 1), outline=PANEL + (255,))
    return c


def frame_overlay() -> Image.Image:
    ov = Image.new("RGBA", (IN_W, IN_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(0, IN_H, 3):
        d.line((0, y, IN_W, y), fill=BG + (38,), width=1)
    return ov


def make_feed() -> None:
    src_path = os.path.join(ART, "live-feed.gif")
    src = Image.open(src_path)
    n = getattr(src, "n_frames", 1)
    dur = src.info.get("duration", 90)
    frames: list[Image.Image] = []
    raw: list[Image.Image] = []
    for i in range(n):
        src.seek(i)
        raw.append(src.convert("RGB"))
    src.close()

    chrome = build_feed_chrome()
    overlay = frame_overlay()
    for full in raw:
        art = full.crop((IN_X, IN_Y, IN_X + IN_W, IN_Y + IN_H))
        graded = Image.fromarray(duotone(np.asarray(art), gamma=0.65, hi=1.4), "RGB")
        canvas = chrome.copy()
        # top-left + bottom-right corner brackets
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rectangle((IN_X - 1, IN_Y - 1, IN_X + IN_W, IN_Y + IN_H), outline=PANEL + (255,))
        d.line((IN_X - 1, IN_Y + 22, IN_X - 1, IN_Y - 1, IN_X + 24, IN_Y - 1), fill=LILAC + (230,), width=2)
        d.line((IN_X + IN_W + 1, IN_Y + IN_H - 22, IN_X + IN_W + 1, IN_Y + IN_H + 1, IN_X + IN_W - 24, IN_Y + IN_H + 1), fill=VIOLET + (240,), width=2)
        canvas.paste(graded, (IN_X, IN_Y))
        # scanlines on top of the art only
        scan = Image.new("RGBA", (IN_W, IN_H), (0, 0, 0, 0))
        scan.alpha_composite(overlay)
        region = canvas.crop((IN_X, IN_Y, IN_X + IN_W, IN_Y + IN_H)).convert("RGBA")
        region = Image.alpha_composite(region, scan).convert("RGB")
        canvas.paste(region, (IN_X, IN_Y))
        frames.append(canvas)

    # one global 96-colour palette for the whole loop
    idxs = [0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n - 1]
    thumbs = [frames[i].resize((FEED_W // 2, FEED_H // 2), Image.LANCZOS) for i in idxs]
    mw, mh = thumbs[0].size
    mosaic = Image.new("RGB", (mw * 3, mh * 2))
    for k, t in enumerate(thumbs):
        mosaic.paste(t, ((k % 3) * mw, (k // 3) * mh))
    pal_img = mosaic.quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pframes = []
    for fr in frames:
        q = Image.new("P", fr.size)
        q.putpalette(pal_img.getpalette())
        q = fr.quantize(palette=pal_img, dither=Image.Dither.NONE)
        pframes.append(q)
    pframes[0].save(
        src_path, save_all=True, append_images=pframes[1:], duration=dur, loop=0,
        optimize=True, disposal=1,
    )
    print(f"live-feed.gif: {FEED_W}x{FEED_H}, {n} frames, {os.path.getsize(src_path) / 1024:.0f} KB")


def restore() -> None:
    paths = ["tools/art/kunoichi.webp", "tools/art/samurai.webp", "tools/art/field-art.webp", "tools/art/live-feed.gif"]
    subprocess.run(["git", "checkout", "HEAD", "--", *paths], cwd=os.path.dirname(HERE), check=True)
    print("restored tools/art files from git HEAD")


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--restore" in sys.argv:
        restore()
        return
    which = args or ["kunoichi", "samurai", "field", "feed"]
    if "kunoichi" in which:
        make_kunoichi()
    if "samurai" in which:
        make_samurai()
    if "field" in which:
        make_field()
    if "feed" in which:
        make_feed()


if __name__ == "__main__":
    main()
