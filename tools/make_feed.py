#!/usr/bin/env python3
"""make_feed.py — turn the sourced Pinterest loop (pin.gif, 540x304, 29 frames)
into the palette-graded, HUD-framed live-feed GIF used as the closing visual.
NOTE: this is the legacy neon pipeline. The committed GIF uses the rebuilt
dark-purple HUD and duotone grade from `tools/regrade_art.py feed`.

Dev-only (needs Pillow + numpy). Output: tools/art/live-feed.gif (copied to
assets/ by tools/build.py).

Pipeline:
  * warm brown/amber background  -> deep violet .. magenta
  * reds (goggles)               -> stay hot pink / neon red
  * mint hair, cyan energy, neon jacket trim -> preserved
  * inner frame 424x239 inside a 464x292 terminal panel (top HUD bar, corner
    brackets, scanlines, border), global 128-colour palette, 90 ms/frame, loop.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = os.path.join(HERE, "fonts", "ShareTechMono-Regular.ttf")
SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/newround/pin.gif"
OUT = os.path.join(HERE, "art", "live-feed.gif")

OUT_W, OUT_H = 464, 292
IN_X, IN_Y, IN_W, IN_H = 20, 42, 424, 239
BAR = (36, 30, 50)       # HUD chrome colours
DIM = (124, 134, 162)
TEXT = (232, 232, 240)
VIOLET = (168, 85, 247)
MAGENTA = (224, 64, 251)
CYAN = (0, 245, 255)
GREEN = (57, 255, 136)
BG = (11, 12, 20)


def grade(im: Image.Image, scale_to=(IN_W, IN_H)) -> Image.Image:
    im = im.convert("RGB").resize(scale_to, Image.LANCZOS)
    hsv = np.asarray(im.convert("HSV")).astype(np.float32) / 255.0
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    hd = h * 360.0  # hue in degrees
    # hot reds/oranges (goggles, laser glow) -> neon red/pink
    red = (hd <= 34) & (s > 0.50) & (v > 0.42)
    # browns / amber background (dark & mid values only; mint hair stays untouched) -> violet..magenta
    warm = (hd > 8) & (hd <= 58) & (s > 0.20) & (v > 0.05) & (v <= 0.64) & (~red)
    newh = hd.copy()
    newh = np.where(red, 338.0 + (hd / 34.0) * 18.0, newh)             # 338..356 deg
    newh = np.where(warm, 264.0 + ((hd - 8.0) / 50.0) * 52.0, newh)    # 264..316 deg
    hsv2 = np.stack([newh / 360.0, np.clip(s * 1.14, 0, 1), np.clip(v * 0.96, 0, 1)], axis=-1)
    rgb = np.asarray(Image.fromarray((hsv2 * 255).astype(np.uint8), "HSV").convert("RGB")).astype(np.float32) / 255.0
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[..., None]
    # deep violet shadows + gentle contrast
    rgb = rgb + (np.clip(1 - lum, 0, 1) ** 1.5) * np.array([0.07, 0.015, 0.16], dtype=np.float32)
    rgb = np.clip((np.clip(rgb, 0, 1) - 0.5) * 1.06 + 0.5, 0, 1)
    return Image.fromarray((rgb * 255).astype(np.uint8), "RGB")


def build_chrome() -> Image.Image:
    """Static HUD panel (frame + top bar), RGB."""
    c = Image.new("RGB", (OUT_W, OUT_H), BG)
    d = ImageDraw.Draw(c, "RGBA")
    f11 = ImageFont.truetype(FONT, 11)
    f8 = ImageFont.truetype(FONT, 8)
    # top bar
    d.ellipse((20, 14, 26, 20), fill=GREEN + (255,))
    d.text((33, 11), "LIVE FEED // OPERATOR", font=f11, fill=TEXT + (255,))
    d.text((33, 24), "github.com/lunalully", font=f8, fill=DIM + (255,))
    d.ellipse((388, 15, 394, 21), fill=MAGENTA + (255,))
    d.text((400, 11), "REC", font=f11, fill=MAGENTA + (255,))
    d.text((444, 24), "STREAM 01", font=f8, fill=DIM + (255,), anchor="ra")
    # separator with a little notch
    d.line((20, 36, 300, 36), fill=VIOLET + (150,), width=1)
    d.line((310, 36, 444, 36), fill=CYAN + (90,), width=1)
    d.polygon([(304, 33), (307, 36), (304, 39), (301, 36)], fill=MAGENTA + (230,))
    # bottom strip
    d.text((20, 283), ">_ 0x7F // FEED.STABLE", font=f8, fill=DIM + (255,))
    d.text((444, 283), "29F · 90MS · LOOP", font=f8, fill=DIM + (255,), anchor="ra")
    # outer + inner border
    d.rectangle((0, 0, OUT_W - 1, OUT_H - 1), outline=(42, 33, 64, 255))
    return c


def finish_frame(src_frame: Image.Image, chrome: Image.Image) -> Image.Image:
    canvas = chrome.copy()
    art = grade(src_frame)
    canvas.paste(art, (IN_X, IN_Y))
    d = ImageDraw.Draw(canvas, "RGBA")
    # inner frame + corner brackets
    d.rectangle((IN_X - 1, IN_Y - 1, IN_X + IN_W, IN_Y + IN_H), outline=VIOLET + (150,))
    d.line((IN_X - 1, IN_Y + 22, IN_X - 1, IN_Y - 1, IN_X + 24, IN_Y - 1), fill=CYAN + (230,), width=2)
    d.line((IN_X + IN_W + 1, IN_Y + IN_H - 22, IN_X + IN_W + 1, IN_Y + IN_H + 1, IN_X + IN_W - 24, IN_Y + IN_H + 1), fill=MAGENTA + (220,), width=2)
    # subtle scanlines over the art
    scan = Image.new("RGBA", (IN_W, IN_H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scan)
    for y in range(0, IN_H, 3):
        sd.line((0, y, IN_W, y), fill=(10, 8, 22, 42), width=1)
    canvas.paste(Image.alpha_composite(art.convert("RGBA"), scan).convert("RGB"), (IN_X, IN_Y))
    return canvas


def main():
    src = Image.open(SRC)
    n = getattr(src, "n_frames", 1)
    dur = src.info.get("duration", 90)
    chrome = build_chrome()
    frames = []
    for i in range(n):
        src.seek(i)
        frames.append(finish_frame(src.convert("RGB"), chrome))
    # global palette: mosaic of representative frames -> adaptive 160 colours
    idxs = [0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n - 1]
    thumbs = [frames[i].resize((OUT_W // 2, OUT_H // 2), Image.LANCZOS) for i in idxs]
    mw, mh = thumbs[0].size
    mosaic = Image.new("RGB", (mw * 3, mh * 2))
    for k, t in enumerate(thumbs):
        mosaic.paste(t, ((k % 3) * mw, (k // 3) * mh))
    pal_img = mosaic.quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = pal_img.getpalette()
    pframes = []
    for fr in frames:
        q = Image.new("P", fr.size)
        q.putpalette(pal)
        q = fr.quantize(palette=pal_img, dither=Image.Dither.NONE)
        pframes.append(q)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    pframes[0].save(
        OUT, save_all=True, append_images=pframes[1:], duration=dur, loop=0,
        optimize=True, disposal=1,
    )
    size = os.path.getsize(OUT) / 1024
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {OUT_W}x{OUT_H}, {n} frames, {size:.0f} KB")
    # preview frame
    frames[10].save("/tmp/opencode/newround/livefeed_frame.jpg", quality=90)


if __name__ == "__main__":
    main()
