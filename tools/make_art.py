#!/usr/bin/env python3
"""make_art.py — turn the sourced anime illustrations into palette-graded,
transparent cut-outs embedded by build.py.

Dev-only helper (needs Pillow, numpy and `rembg` with onnxruntime):
    python3 -m pip install --user --break-system-packages rembg
    python3 tools/make_art.py

The processed files (tools/art/*.webp) and the source metadata
(tools/art/CREDITS.md) are committed, so normal builds only need `fonttools`.
NOTE: the committed WebPs are in the current dark-purple stealth grade.
This script produces the older neon grade; run `python3 tools/regrade_art.py`
afterwards to bring the cut-outs/composite back to the purple duotone palette.

Sources (Wallhaven, see CREDITS.md):
    q2x3w7  https://wallhaven.cc/w/q2x3w7   -> kunoichi.webp  (hero banner)
    961dd8  https://wallhaven.cc/w/961dd8   -> samurai.webp   (field notes panel)
"""
from __future__ import annotations

import os
import sys
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art")
CACHE = os.environ.get("ART_CACHE", "/tmp/opencode/art_src")

SOURCES = {
    "q2x3w7": "https://w.wallhaven.cc/full/q2/wallhaven-q2x3w7.jpg",
    "961dd8": "https://w.wallhaven.cc/full/96/wallhaven-961dd8.png",
    "we7qdr": "https://w.wallhaven.cc/full/we/wallhaven-we7qdr.png",
}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def fetch(key: str) -> str:
    os.makedirs(CACHE, exist_ok=True)
    ext = SOURCES[key].rsplit(".", 1)[1]
    path = os.path.join(CACHE, f"{key}.{ext}")
    if not os.path.exists(path) or os.path.getsize(path) < 50000:
        req = urllib.request.Request(SOURCES[key], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
            f.write(r.read())
    return path


def cutout(key: str, max_h: int = 2100) -> Image.Image:
    from rembg import new_session, remove

    im = Image.open(fetch(key)).convert("RGB")
    if im.height > max_h:
        im = im.resize((round(im.width * max_h / im.height), max_h), Image.LANCZOS)
    out = remove(im, session=new_session("isnet-anime"), alpha_matting=False, post_process_mask=True)
    out = out.crop(out.getbbox())
    return out


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def rgb_array(im: Image.Image):
    arr = np.asarray(im).astype(np.float32)
    return arr[..., :3].copy(), arr[..., 3] / 255.0


def to_image(rgb, alpha) -> Image.Image:
    out = np.zeros((*rgb.shape[:2], 4), dtype=np.uint8)
    out[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(alpha * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def rim_light(rgb, alpha, side="left", color=(120, 220, 255), dx=9, dy=5, strength=0.8, blur=4.0, y0=0.0, y1=1.0):
    """Add a neon rim to the silhouette edge facing `side`."""
    a = alpha
    if side == "left":
        shifted = np.zeros_like(a)
        shifted[:, dx:] = a[:, :-dx]
        shifted[dy:, :] = np.maximum(shifted[dy:, :], np.roll(a, dy, axis=0)[dy:, :])
    elif side == "right":
        shifted = np.zeros_like(a)
        shifted[:, :-dx] = a[:, dx:]
        shifted[dy:, :] = np.maximum(shifted[dy:, :], np.roll(a, dy, axis=0)[dy:, :])
    else:  # top
        shifted = np.zeros_like(a)
        shifted[dy:, :] = a[:-dy, :]
    edge = np.clip(a - shifted, 0, 1)
    # vertical window
    h, w = a.shape
    ys = np.linspace(0, 1, h)[:, None]
    win = smoothstep(y0 - 0.08, y0 + 0.08, ys) * (1 - smoothstep(y1 - 0.08, y1 + 0.08, ys))
    edge = edge * win
    e8 = (edge * 255).astype(np.uint8)
    e_img = Image.fromarray(e8).filter(ImageFilter.GaussianBlur(blur))
    e = np.asarray(e_img).astype(np.float32) / 255.0 * strength
    for c in range(3):
        rgb[..., c] = rgb[..., c] + e * color[c] * (1.0 - 0.35 * alpha) * 1.6
    # second tighter, brighter core
    e_img2 = Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    e2 = np.asarray(e_img2).astype(np.float32) / 255.0 * strength * 0.85
    for c in range(3):
        rgb[..., c] = rgb[..., c] + e2 * min(255, color[c] * 1.15) * 0.65
    return rgb


def save_webp(im: Image.Image, name: str, height: int):
    w = round(im.width * height / im.height)
    im2 = im.resize((w, height), Image.LANCZOS)
    path = os.path.join(ART, name)
    im2.save(path, "WEBP", quality=90, method=6, exact=True)
    print(f"{name}: {im2.size} {os.path.getsize(path)/1024:.1f} KB")
    return im2


# ---------------------------------------------------------------------------
# 1) green-haired masked kunoichi -> hero banner
# ---------------------------------------------------------------------------
def make_kunoichi():
    im = cutout("q2x3w7", 2100)
    im = ImageOps.mirror(im)  # face left, toward the title
    rgb, a = rgb_array(im)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # --- selective palette grade -----------------------------------------
    # hair / eyes / ribbons: olive -> neon mint green
    grn = smoothstep(4, 26, g - np.maximum(r * 0.98, b * 0.80)) * smoothstep(40, 90, lum) ** 0.6 * (1 - smoothstep(225, 252, lum))
    rgb[..., 0] = rgb[..., 0] - grn * r * 0.13 + grn * 4
    rgb[..., 1] = rgb[..., 1] + grn * g * 0.10 + grn * 8
    rgb[..., 2] = rgb[..., 2] + grn * g * 0.22 + grn * 10
    # cloak / purple cloth: push toward electric violet
    pur = smoothstep(6, 34, b - g * 1.02) * smoothstep(0, 40, r - g * 0.80)
    rgb[..., 0] = rgb[..., 0] + pur * 10
    rgb[..., 1] = rgb[..., 1] - pur * g * 0.08
    rgb[..., 2] = rgb[..., 2] + pur * 26
    # pink tassels -> magenta
    pnk = smoothstep(18, 50, r - g) * smoothstep(-10, 25, b - g * 0.85)
    rgb[..., 0] = rgb[..., 0] + pnk * 12
    rgb[..., 2] = rgb[..., 2] + pnk * 26
    rgb[..., 1] = rgb[..., 1] - pnk * 6

    # cold violet shadows + contrast/saturation
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[..., None]
    sat = 1.14
    rgb = lum + (rgb - lum) * sat
    rgb = (rgb - 128) * 1.07 + 128 + 2
    shadow = np.clip(1 - lum / 255.0, 0, 1) ** 1.6
    rgb = rgb + shadow * np.array([20, 6, 44], dtype=np.float32) * 0.9
    # lift cool/violet highlights slightly
    hi = np.clip((lum - 150) / 105.0, 0, 1)
    rgb = rgb + hi * np.array([6, 0, 18], dtype=np.float32)

    # --- neon rim lights (light comes from the scene, left/top) ----------
    rgb = rim_light(rgb, a, "left", color=(0, 225, 255), dx=10, dy=4, strength=0.62, blur=4.5, y0=0.0, y1=0.82)
    rgb = rim_light(rgb, a, "left", color=(168, 85, 247), dx=4, dy=2, strength=0.55, blur=3.0, y0=0.0, y1=0.95)
    rgb = rim_light(rgb, a, "right", color=(224, 64, 251), dx=5, dy=2, strength=0.4, blur=5.0, y0=0.03, y1=0.6)

    out = to_image(rgb, a)
    save_webp(out, "kunoichi.webp", 720)
    # QA preview on the new background colour
    bg = Image.new("RGBA", (out.width, out.height), (8, 9, 13, 255))
    bg.alpha_composite(out)
    bg.convert("RGB").resize((round(bg.width * 760 / bg.height), 760), Image.LANCZOS).save("/tmp/opencode/imgs/qa_kunoichi.jpg", quality=90)


# ---------------------------------------------------------------------------
# 2) blindfolded swordswoman with crimson neon blade -> field notes panel
# ---------------------------------------------------------------------------
def make_samurai():
    im = cutout("961dd8", 2000)
    # keep head + torso + blade, trim empty bottom rows a little
    w, h = im.size
    im = im.crop((0, 0, w, int(h * 0.93)))
    rgb, a = rgb_array(im)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = (0.299 * r + 0.587 * g + 0.114 * b)[..., None]

    # brighten the dark illustration, boost contrast
    rgb = np.clip((rgb - 10) * 1.28, 0, 255)
    rgb = lum * 0.35 + rgb * 0.65
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[..., None]
    # shadows -> cold violet, keep reds/magentas hot
    shadow = np.clip(1 - lum / 170.0, 0, 1) ** 1.5
    rgb = rgb + shadow * np.array([16, 4, 38], dtype=np.float32)
    # crimson -> burnt magenta / neon red
    red = smoothstep(30, 110, r - np.maximum(g, b * 0.72))
    rgb[..., 0] = rgb[..., 0] + red * 34
    rgb[..., 2] = rgb[..., 2] + red * 26
    rgb[..., 1] = rgb[..., 1] + red * 4
    # push overall saturation
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[..., None]
    rgb = lum + (rgb - lum) * 1.18

    # neon rims: cyan/violet from the left, magenta from upper right (blade)
    rgb = rim_light(rgb, a, "left", color=(168, 85, 247), dx=7, dy=3, strength=0.75, blur=4.0, y0=0.02, y1=0.98)
    rgb = rim_light(rgb, a, "left", color=(0, 225, 255), dx=3, dy=1, strength=0.45, blur=2.2, y0=0.05, y1=0.7)
    rgb = rim_light(rgb, a, "right", color=(224, 64, 251), dx=6, dy=2, strength=0.55, blur=5.0, y0=0.0, y1=0.75)

    out = to_image(rgb, a)
    save_webp(out, "samurai.webp", 460)
    bg = Image.new("RGBA", (out.width, out.height), (8, 9, 13, 255))
    bg.alpha_composite(out)
    bg.convert("RGB").save("/tmp/opencode/imgs/qa_samurai.jpg", quality=90)




# ---------------------------------------------------------------------------
# 3) field-notes composite: sourced night-shrine street + swordswoman cut-out
#    (baked into one 2x WebP: 1692x376 for the 846x188 README panel)
# ---------------------------------------------------------------------------
def make_field():
    S = 2  # 2x output
    W, H = 846 * S, 188 * S
    # --- background (Wallhaven we7qdr: Spirited Away night street, upscaled) ---
    bg_src = Image.open(fetch("we7qdr")).convert("RGB")
    # crop 4.5:1 band around the lanterns / shrine roof / neon CAFE sign
    crop = bg_src.crop((0, 360, 5760, 360 + 1280)).resize((W, H), Image.LANCZOS)
    rgb, _ = rgb_array(crop.convert("RGBA"))
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hot = np.clip((r - np.maximum(g, b * 0.8)) * 1.8, 0, 1)[..., None]
    mapped = np.stack([np.clip(r * 1.05 + 12, 0, 255), g * 0.55 + 12, b * 0.85 + 60], axis=-1)
    rgb = rgb * (1 - hot) + mapped * hot
    rgb[..., 0] *= 0.92
    rgb[..., 1] *= 0.86
    rgb[..., 2] *= 1.08
    rgb = np.clip((rgb - 127.5) * 1.1 + 127.5, 0, 255) * 0.86
    bg = to_image(np.clip(rgb, 0, 255), np.ones((H, W), dtype=np.float32))

    # --- darken left side for the HUD text -------------------------------------------------
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = np.zeros((H, W, 4), dtype=np.uint8)
    xs = np.arange(W)
    f = 0.35 * np.clip(1 - xs / (520 * S), 0, 1)
    px[..., 0], px[..., 1], px[..., 2] = 8, 9, 13
    px[..., 3] = (f[None, :] * 255).astype(np.uint8)
    bg.alpha_composite(Image.fromarray(px, "RGBA"))

    # --- character geometry (matches the previous 1x layout, scaled 2x) -------------------
    sam = Image.open(os.path.join(ART, "samurai.webp")).convert("RGBA")
    img_h = 220 * S
    img_w = round(img_h * 394 / 460)
    ix, iy = W - img_w - 10 * S, -14 * S
    cxc, cyc = ix + img_w * 0.5, 96 * S

    # magenta/violet halo behind her
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    for rr, al in [(150, 30), (120, 36), (90, 44)]:
        hd.ellipse((cxc - rr * S, cyc - rr * 0.8 * S, cxc + rr * S, cyc + rr * 0.8 * S), fill=(168, 60, 230, al))
    halo = halo.filter(ImageFilter.GaussianBlur(28 * S * 0.5))
    bg.alpha_composite(halo)

    # dark vignette so the character and background separate cleanly
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for rr, al in [(205, 140), (158, 115), (108, 80)]:
        vd.ellipse((cxc + 10 * S - rr * S, cyc - rr * 0.7 * S, cxc + 10 * S + rr * S, cyc + rr * 0.7 * S), fill=(8, 9, 13, al))
    vig = vig.filter(ImageFilter.GaussianBlur(32 * S * 0.5))
    bg.alpha_composite(vig)

    ch = sam.resize((img_w, img_h), Image.LANCZOS)
    bg.alpha_composite(ch, (ix, iy))

    # --- bottom fade + scanlines ----------------------------------------------------------
    fade = np.zeros((H, W, 4), dtype=np.uint8)
    ys = np.arange(H)
    t = np.clip((ys - 124 * S) / (64 * S), 0, 1) ** 1.2 * 0.9
    fade[..., 0], fade[..., 1], fade[..., 2] = 8, 9, 13
    fade[..., 3] = (t[:, None] * 255).astype(np.uint8)
    bg.alpha_composite(Image.fromarray(fade, "RGBA"))

    scan = np.zeros((H, W, 4), dtype=np.uint8)
    scan[:: 4 * S // 2, :, 0] = 168
    scan[:: 4 * S // 2, :, 1] = 85
    scan[:: 4 * S // 2, :, 2] = 247
    scan[:: 4 * S // 2, :, 3] = 20
    bg.alpha_composite(Image.fromarray(scan, "RGBA"))

    # save 2x WebP (embedded by pieces.build_field_notes)
    out = os.path.join(ART, "field-art.webp")
    bg.convert("RGB").save(out, "WEBP", quality=86, method=6)
    print(f"field-art.webp: {bg.size} {os.path.getsize(out)/1024:.1f} KB")
    # 1x QA preview
    bg.convert("RGB").resize((846, 188), Image.LANCZOS).save("/tmp/opencode/imgs/qa_field.jpg", quality=90)


def main():
    os.makedirs(ART, exist_ok=True)
    os.makedirs("/tmp/opencode/imgs", exist_ok=True)
    which = sys.argv[1:] or ["kunoichi", "samurai", "field"]
    if "kunoichi" in which:
        make_kunoichi()
    if "samurai" in which:
        make_samurai()
    if "field" in which:
        make_field()


if __name__ == "__main__":
    main()
