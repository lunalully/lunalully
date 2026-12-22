# tools/

Everything in `assets/` and `README.md` is generated from this folder. Edit the
source here and rebuild — don't hand-edit generated files.

## Architecture (hybrid README)

* **Real, selectable text** — all section headings, paragraphs, lists, tool
  names, project descriptions, telemetry numbers, links and the closing
  tagline are plain Markdown/HTML in `README.md`. They render with GitHub's
  native Primer styles (dark/light themes, mobile wrapping, screen readers).
* **Custom SVG** — hero banner, section dividers, inline section badges,
  discipline/project/uplink icon chips, individual tech-logo chips, the
  field-notes illustration, telemetry charts and the footer ornament.
  SVG text is outlines (fonts cannot load in `<img>`-embedded SVG and GitHub
  sanitises inline SVG/CSS), with `<title>`/`<desc>` plus README `alt` text.
* **Sourced anime art** — two palette-graded, background-removed cut-outs
  embedded as WebP data URIs (see `art/CREDITS.md`): the kunoichi in the hero
  banner and the crimson-blade swordswoman in the field-notes panel.

## Pipeline

| file | purpose |
| --- | --- |
| `build.py` | Cleans `assets/`, builds every SVG and writes `README.md` (real text + telemetry values). |
| `banner.py` | Hero banner `assets/banner.svg` (846×266): vector neo-Tokyo scene + embedded kunoichi + typography/HUD. |
| `pieces.py` | `divider.svg`, `badge-01..07.svg`, icon chips, `tech/*.svg` logos & language dots, `field-notes.svg`, `telemetry.svg`, `footer-ornament.svg`. |
| `svgkit.py` | Glyph-outline text renderer (fontTools), palette tokens, gradients/filters, icon library. |
| `brand_icons.py` | Brand glyph paths from [Simple Icons](https://simpleicons.org) (CC0-1.0); trademarks belong to their owners. |
| `make_art.py` | Dev-only: downloads the sourced illustrations, removes backgrounds (`rembg`), grades them to the palette and writes `art/*.webp`. |
| `art/` | Processed WebP cut-outs embedded by the build + `CREDITS.md`. |
| `fetch_telemetry.py` | GitHub GraphQL API → `data/telemetry.json` (real stats only; nothing invented). |
| `preview.py` | Renders `README.md` through **GitHub's Markdown API** (real GFM + sanitizer), saves `preview/github-rendered.html`, then wraps it in Primer CSS at the 846 px profile column (`preview/preview-{dark,light}.html`). |
| `validate.py` | Checks real-text requirements, required links, local assets, SVG hygiene & palette, telemetry sync and the GitHub-rendered HTML. |
| `fonts/` | TTFs used to outline SVG text (OFL — Share Tech Mono, JetBrains Mono, Chakra Petch, Goldman, Russo One, Noto Sans JP subset). |
| `vendor/` | `github-markdown-css` (MIT) used only by the local preview. |
| `render_svg.py` | Dev helper: rasterise one SVG through headless Chromium (needs Pillow). |

## Rebuild

```bash
python3 tools/fetch_telemetry.py   # optional locally: uses GITHUB_TOKEN or `gh` login
python3 tools/build.py             # assets/** + README.md
python3 tools/preview.py           # GitHub Markdown API render -> preview/*.html
python3 tools/validate.py          # static + rendered-HTML checks
```

Build needs Python 3.10+ and `fonttools` (`pip install fonttools`). The daily
GitHub Action (`.github/workflows/telemetry.yml`) runs the same chain and
commits refreshed telemetry (real-text numbers, alt text, charts, preview
HTML). `preview/preview.png` is a manually refreshed screenshot.

## GitHub rendering constraints handled here

* GitHub strips `<style>`, inline `style`, `<script>`, JS and inline SVG, and
  does not load external fonts/CSS inside README content. That is why custom
  neon styling lives only in SVG images while content stays as real text.
* Allowed HTML actually preserved by GitHub's sanitizer (verified against
  `POST /markdown`): `<p align>`, `<img align="absmiddle" width height alt>`,
  `<kbd>`, `<table>/<tr>/<th>/<td align>`, `<a href>`, `<sub>`, `<strong>`.
* Mobile: no fixed-width text tables (only one 4-column stats table), inline
  images wrap naturally, all wide SVGs scale with `max-width: 100%`.

## Privacy

The repository stays **private** until Luna explicitly authorises making the
`lunalully/lunalully` repo public (profile READMEs only render on the public
profile when the repo is public).
