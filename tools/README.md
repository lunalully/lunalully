# tools/

Everything in `assets/` and `README.md` is generated from this folder
(`python3 tools/build.py`). Edit the source here, not the generated files.

## Architecture (hybrid README)

* **Real, selectable text** — headings, paragraphs, lists, tool names, project
  descriptions, links and the closing tagline are Markdown/HTML in `README.md`
  and render with GitHub's native Primer styles (themes, mobile wrapping,
  screen readers).
* **Custom local assets** — hero banner, section dividers, inline section
  badges, discipline/project/uplink chips, official tech logos, the sourced
  field-notes scene and the footer ornament are SVG (text inside SVG converted
  to outlines); the telemetry **LIVE FEED** is an animated GIF.
* **Live telemetry (request-time images)** — 06 // TELEMETRY embeds:
  * `github-readme-stats` stats + top-languages cards (palette-themed),
  * `shields.io` dynamic-JSON counters (PUBLIC REPOS / FOLLOWERS from
    `api.github.com/users/lunalully`, CONTRIBUTIONS · 1Y from
    `github-contributions-api.jogruber.de`, ~2 min cache),
  * `assets/live-feed.gif` (local, palette-graded loop inside a HUD panel).
  Nothing numeric is hard-coded or needs a scheduled commit workflow.

## Files

| file | purpose |
| --- | --- |
| `build.py` | Cleans `assets/`, builds every SVG, copies `live-feed.gif`, writes `README.md` (text + live telemetry URLs). |
| `banner.py` | `assets/banner.svg` (846×266): vector neo-Tokyo scene + embedded `kunoichi.webp` + HUD typography. |
| `pieces.py` | `divider.svg`, `badge-01..07.svg`, icon chips, `tech/*.svg` (official logos + Simple Icons), `dot-*.svg`, `field-notes.svg`, `footer-ornament.svg`. |
| `svgkit.py` | Outline-text renderer (fontTools), palette tokens, gradients/filters, vector icon library. |
| `brand_icons.py` | Brand glyph paths from [Simple Icons](https://simpleicons.org) (CC0-1.0). |
| `make_art.py` | Dev: sources → `art/kunoichi.webp`, `art/samurai.webp`, `art/field-art.webp` (rembg + palette grading + composite). |
| `make_logos.py` | Dev: official logo crops → `art/logos/*.png` (96 px transparent, embedded in the chips). |
| `make_feed.py` | Dev: Pinterest loop → palette-graded HUD `art/live-feed.gif`. |
| `art/` | Committed processed assets (`*.webp`, `live-feed.gif`, `logos/`) + `CREDITS.md`. |
| `preview.py` | POSTs README to **GitHub's Markdown API** (real GFM + sanitizer), saves `preview/github-rendered.html` and wraps it in Primer CSS at the 846 px profile column (`preview-dark/light.html`). Needs `GITHUB_TOKEN`/`gh`, or reuses the cached fragment. |
| `validate.py` | Static + rendered-HTML checks (real text, links, local assets, SVG hygiene/palette, live endpoints with `--online`). |
| `fonts/` | TTFs for outlined SVG text (OFL). |
| `vendor/` | `github-markdown-css` (MIT) for local previews. |
| `render_svg.py` | Dev: rasterise one SVG via headless Chromium (Pillow). |

## Rebuild & validate

```bash
python3 tools/build.py                   # assets/** + README.md (needs fonttools)
python3 tools/preview.py                 # GitHub Markdown API render -> preview/*.html
python3 tools/validate.py --online       # static checks + live telemetry endpoints
```

CI (`.github/workflows/build.yml`) runs `build.py` (asserts the generated files
are deterministic), `preview.py` and `validate.py --online` on pushes/PRs.
`preview/preview.png` is a manually refreshed screenshot of the rendered
README.

## GitHub constraints handled

* GitHub strips `<style>`, inline `style`, `<script>`, JS and inline `<svg>`,
  and loads no external CSS/fonts inside README content — so all custom neon
  styling lives in SVG/GIF assets while content stays real text.
* Verified preserved by GitHub's sanitizer (`POST /markdown`): `<p align>`,
  `<img align="absmiddle" width height alt>`, `<kbd>`, `<a href>`, `<sub>`,
  `<strong>`, fenced code blocks and blockquotes.
* Mobile: no HTML tables; inline chips wrap; wide SVGs and GIF scale with
  `max-width: 100%`.

## Privacy

The repository stays **private** until Luna explicitly authorises making
`lunalully/lunalully` public (profile READMEs only render on the public
profile when the repo is public).
