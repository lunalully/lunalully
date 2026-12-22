# tools/

Everything in `assets/` and `README.md` is generated from this folder — edit
the source here and rebuild instead of hand-editing generated files.

| file | purpose |
| --- | --- |
| `build.py` | Builds every SVG in `assets/` and `README.md` (content, layout, telemetry panels). |
| `banner.py` | Vector illustration + typography for `assets/banner.svg` (moon, pagoda, sakura, hacker, katana, title). |
| `svgkit.py` | Tiny SVG toolkit: glyph-outline text renderer (fontTools), gradients, filters, neon card helper, icons. |
| `brand_icons.py` | Brand glyph paths extracted from [Simple Icons](https://simpleicons.org) (CC0-1.0); trademarks belong to their owners. |
| `fetch_telemetry.py` | Pulls real numbers for `lunalully` from the GitHub GraphQL API into `data/telemetry.json` (no invented statistics). |
| `preview.py` | Wraps `README.md` in a GitHub-like 846px profile column (`preview/preview-{dark,light}.html`). |
| `validate.py` | Static checks: README tags/links/layout, local assets, SVG hygiene, telemetry consistency. |
| `fonts/` | TTF files used to convert all text to outlines (see credits below). |
| `vendor/` | `github-markdown-css` (MIT) used only by the local preview. |
| `render_svg.py` | Dev helper: rasterise a single SVG through headless Chromium (needs Pillow). |

## Rebuild

```bash
python3 tools/fetch_telemetry.py   # optional: needs `gh` login or GITHUB_TOKEN
python3 tools/build.py             # assets/*.svg + README.md
python3 tools/preview.py           # preview/preview-dark.html + preview-light.html
python3 tools/validate.py          # sanity checks
```

Requires Python 3.10+ and `fonttools` (`pip install fonttools`). No other
runtime dependencies are needed for the build.

The GitHub Action in `.github/workflows/telemetry.yml` runs
`fetch_telemetry.py → build.py → preview.py → validate.py` daily (and on
demand) and commits the refreshed activity/language panels and README alt
text. The repository must be **public** for its README to appear on the
GitHub profile page; while it is private, nothing is shown publicly.

## Why text is converted to outlines

SVG files embedded from a README are loaded by browsers as images: they cannot
fetch external fonts, scripts or stylesheets. Every string is therefore
converted to glyph paths and stored once per SVG (`<defs>` + `<use>`), so the
typography is identical on every OS/browser. `<title>`, `<desc>` and the
README `alt` attributes carry the textual content for accessibility/SEO.
If a browser ignores SVG filters, only the soft glow layers disappear.

## Editing content

- Profile copy, section cards, project cards, links and the README layout live
  in `tools/build.py` (`PROFILE_LINES`, `DISCIPLINES`, `ENV_CARDS`, builders at
  the bottom).
- Telemetry is generated from `data/telemetry.json`; never hard-code stats.
- Layout model: one `<p>` per section, lines separated by `<br>`, adjacent
  `<img>` tags with **no whitespace** between them. Every image has
  `align="top"` and width attributes; lines inside a `<p>` are designed to sum
  to the 846px desktop column width (validated by `validate.py`). Paragraphs
  use `align="center"`, `align="left"` or `align="right"`; on narrow screens
  inline images wrap and shrink via GitHub's `img { max-width: 100% }`.

## Fonts (all SIL Open Font License 1.1, from Google Fonts)

- Share Tech Mono — Carrois Corporate / Astigmatic
- JetBrains Mono — The JetBrains Mono Project Authors
- Chakra Petch — Cadson Demak
- Russo One — Jovanny Lemonad
- Goldman — Jaikishan Patel
- Noto Sans JP — Google LLC (subset with only 夢 生 き る, weight 700)
