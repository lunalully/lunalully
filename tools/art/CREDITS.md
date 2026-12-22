# Illustration credits & licenses

The two character illustrations embedded in the generated SVGs were sourced
from the public internet (Wallhaven) and processed by `tools/make_art.py`
(background removed with `rembg`/`isnet-anime`, palette-graded, resized and
exported as WebP). **Copyright remains with the original artists /
rightsholders** — these artworks are used here as fan-made artwork for a
personal, non-commercial GitHub profile. If you plan to reuse this repository
elsewhere, replace them with artwork you have rights to.

| embedded asset | used in | source | notes |
| --- | --- | --- | --- |
| `kunoichi.webp` | `assets/banner.svg` (hero) | <https://wallhaven.cc/w/q2x3w7> · Wallhaven uploader *Yukinoshita* | Fan art of Kuki Shinobu (*Genshin Impact*); Wallhaven tag credits artist **YUTOU**. Mirrored, background removed, colour-graded toward violet / neon-mint / magenta, cyan+magneta rim lights. |
| `samurai.webp` | `assets/field-notes.svg` | <https://wallhaven.cc/w/961dd8> · original source: <https://www.pixiv.net/en/artworks/77688357> | *Fate* series fan art (blindfolded swordswoman with a crimson blade). Background removed, colour-graded toward crimson/magenta/violet, rim lights added. |

## Reproducing the processed files

```bash
python3 -m pip install --user --break-system-packages rembg   # needs Pillow + numpy too
python3 tools/make_art.py          # downloads sources if needed, writes tools/art/*.webp
python3 tools/build.py             # embeds the WebP files as data URIs in the SVGs
```

The generated WebP files are committed so a normal build only needs
`fonttools`. Source files are not committed (only the processed cut-outs).

## Everything else

All other artwork (banner scene, moon, pagoda, sakura, skyline, torii, Fuji,
badges, icons, charts, ornaments, carets) is original vector work generated
from `tools/banner.py`, `tools/pieces.py` and `tools/svgkit.py`. Brand logos in
`assets/tech/` come from [Simple Icons](https://simpleicons.org) (CC0-1.0) and
custom redraws; all trademarks belong to their respective owners.
