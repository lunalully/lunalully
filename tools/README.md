# tools/

Everything in `assets/` and `README.md` is generated from this folder
(`python3 tools/build.py`). Edit the source here, not the generated files.

## Architecture (minimal dark-purple profile README)

* **Real, selectable text** — only two compact sections (`// PROFILE` and
  `// SELECTED WORK`) plus a closing contact row; everything is plain
  Markdown/HTML in `README.md` and follows GitHub's native theme, mobile
  wrapping and accessibility. Media (field-notes strip + LIVE FEED GIF) sits
  between the selected work and the contact row, without extra headings.
* **Local-only visuals** — hero banner, field-notes strip, the animated
  `LIVE FEED` GIF and the GitHub/LinkedIn icon chips are local assets. The
  README embeds no third-party images, counters or scripts: no tracking
  pixels, no external uptime dependency, nothing fetched off-GitHub.
* **Identity** — dark purple / stealth palette defined in `svgkit.py`:
  `#08060D`, `#120B1C`, `#241336`, `#7136A5`, `#A78BC5`, `#A09AA8`, `#E8E3ED`.
* **Legacy assets preserved** — old badges, dividers, tech logos, dots,
  discipline/project icons and footer ornament are still generated in
  `assets/` (nothing was deleted); they are simply no longer referenced by
  `README.md`.
* **OPSEC** — README copy uses the HEXRA / @lunalully handle only; no full
  personal name, e-mail, online-status chrome or third-party embeds.

## Files

| file | purpose |
| --- | --- |
| `build.py` | Cleans `assets/`, builds every SVG, copies `live-feed.gif`, writes `README.md`. |
| `banner.py` | `assets/banner.svg` (846×240): purple moon + pagoda scene, duotone kunoichi, HEXRA wordmark, terminal prompt. |
| `pieces.py` | Legacy badges/dividers/dots/icons/tech logos/footer + the field-notes strip frame/HUD. |
| `svgkit.py` | Outline-text renderer (fontTools), palette tokens, SVG primitives, icon library. |
| `brand_icons.py` | Brand glyph paths from [Simple Icons](https://simpleicons.org) (CC0-1.0). |
| `regrade_art.py` | Dev: regrades committed `tools/art/*` rasters and `live-feed.gif` to the purple stealth palette (duotone + rebuilt HUD). |
| `make_art.py` | Dev: original sources → `kunoichi.webp`, `samurai.webp`, `field-art.webp` (then run `regrade_art.py`). |
| `make_feed.py` | Dev: Pinterest loop → HUD `live-feed.gif` (then run `regrade_art.py feed`). |
| `make_logos.py` | Dev: official logo crops → `tools/art/logos/*.png`. |
| `art/` | Committed processed assets (`*.webp`, `live-feed.gif`, `logos/`) + `CREDITS.md`. |
| `preview.py` | POSTs `README.md` to **GitHub's Markdown API** (real GFM + sanitizer) → `preview/github-rendered.html`, `preview-dark/light.html`. |
| `validate.py` | Static + rendered-HTML checks; `--online` also checks the profile links. |
| `fonts/` | TTFs for outlined SVG text (OFL). |
| `vendor/` | `github-markdown-css` (MIT) for local previews. |
| `render_svg.py` | Dev: rasterise one SVG via headless Chromium (Pillow). |

## Rebuild & validate

```bash
python3 -m pip install --user fonttools     # build dependency
python3 tools/build.py                      # assets/** + README.md
python3 tools/preview.py                    # GitHub Markdown API render -> preview/*.html
python3 tools/validate.py --online          # static, rendered and link checks
```

`regrade_art.py` only needs Pillow + numpy and the committed `tools/art/*`
files (pass `--restore` to bring back the pre-regrade versions from git HEAD).
CI (`.github/workflows/build.yml`) runs `build.py` (asserts the generated
files are deterministic), `preview.py` and `validate.py --online` on
pushes/PRs. `preview/preview.png` is a manually refreshed 846 px screenshot of
the rendered README.

## GitHub constraints handled

* GitHub strips `<style>`, inline `style`, `<script>`, JS and inline `<svg>`,
  and loads no external CSS/fonts inside README content — custom styling lives
  in SVG/GIF assets while all content stays real text.
* Verified preserved by GitHub's sanitizer (`POST /markdown`): `<p align>`,
  `<img width alt>`, `<a href>`, `<strong>`, blockquotes and inline code.
* Mobile: no HTML tables; inline chips wrap; wide SVGs and the GIF scale with
  `max-width: 100%`.

## Notes

* The old live stats cards (github-readme-stats) and shields.io counters were
  removed on purpose: they clashed with the palette, duplicated "telemetry"
  copy and added third-party requests. The animated `live-feed.gif` was kept.
* The Portfolio link was removed from the README because
  `https://lunalully.github.io/Cybersecurity-Portifolio/` returned 404 (the
  repo is currently private / Pages disabled). Re-add it to `build_readme()`
  once the site is published; `assets/icon-portfolio.svg` is still generated.
