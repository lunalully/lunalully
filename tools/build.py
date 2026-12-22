#!/usr/bin/env python3
"""build.py — generates assets/*.svg, copies live-feed.gif and writes README.md.

Run:  python3 tools/build.py

Design: hybrid GitHub README.
  * Hero banner, dividers, inline icon chips, official tech logos, sourced
    field-notes scene, footer ornament are local SVG/GIF assets.
  * All substantive content — headings, paragraphs, lists, tool names,
    project descriptions, links — is real selectable Markdown/HTML text.
  * TELEMETRY is live: request-time cards (github-readme-stats), real-time
    shields.io counters (GitHub API / contributions API, ~2 min cache) and
    the local animated LIVE FEED loop (assets/live-feed.gif).
"""
from __future__ import annotations

import os
import shutil
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pieces
from banner import build_banner
from svgkit import ASSETS, ART, ROOT

URL_GITHUB = "https://github.com/lunalully"
URL_REPOS = "https://github.com/lunalully?tab=repositories"
URL_LUNATIC = "https://github.com/lunalully/lunatic"
URL_KOFFUSTER = "https://github.com/lunalully/koffuster"
URL_LINKEDIN = "https://www.linkedin.com/in/luna-ferreira-reges/"
URL_PORTFOLIO = "https://lunalully.github.io/Cybersecurity-Portifolio/"

DISCIPLINES = [
    ("icon-web.svg", "WEB APPLICATION SECURITY", [
        "Authentication & Session Management",
        "Authorization & Access Control",
        "IDOR / BOLA",
        "Business Logic Vulnerabilities",
        "Injection Attacks",
        "Client-Side Security",
    ]),
    ("icon-api.svg", "API SECURITY", [
        "REST API Security",
        "Endpoint Discovery",
        "Authentication Testing",
        "Authorization Testing",
        "API Attack Surface Analysis",
    ]),
    ("icon-appsec.svg", "APPLICATION SECURITY", [
        "Vulnerability Assessment",
        "Security Testing",
        "Security Misconfigurations",
        "JavaScript Analysis",
        "HTTP Protocol Analysis",
    ]),
    ("icon-offsec.svg", "OFFENSIVE RESEARCH", [
        "Reconnaissance",
        "Exploitation Research",
        "Custom Tooling",
        "Red Team Operations",
        "Malware Research",
    ]),
]

TECH = [
    ("LANGUAGES & SCRIPTING", [("python", "Python"), ("go", "Go"), ("bash", "Bash"), ("c", "C"), ("javascript", "JavaScript"), ("php", "PHP")]),
    ("WEB & API TESTING", [("burp", "Burp Suite"), ("caido", "Caido"), ("zap", "OWASP ZAP"), ("sqlmap", "SQLMap"), ("nuclei", "Nuclei")]),
    ("RECONNAISSANCE", [("nmap", "Nmap"), ("subfinder", "Subfinder"), ("httpx", "httpx"), ("katana", "Katana"), ("ffuf", "ffuf"), ("gobuster", "Gobuster")]),
    ("SYSTEMS & INFRASTRUCTURE", [("linux", "Linux"), ("docker", "Docker"), ("git", "Git"), ("github", "GitHub")]),
]

PROJECTS = [
    (
        "icon-lunatic.svg", "Lunatic", URL_LUNATIC,
        "Passive subdomain reconnaissance written in **Go** — queries third-party OSINT sources only "
        "(Certificate Transparency, web archives, passive DNS, asset search engines) and never scans, "
        "brute-forces, resolves or sends HTTP requests to the target.",
        "`passive recon` · `Go`",
    ),
    (
        "icon-koffuster.svg", "Koffuster", URL_KOFFUSTER,
        "Active enumeration utility for the terminal, written in **KOF** — six modes in one binary: "
        "directory, DNS-over-HTTPS subdomain, vhost, `FUZZ` payload, S3/GCS bucket and read-only TFTP checks. "
        "It reports enumeration findings and never exploits anything.",
        "`active enumeration` · `KOF`",
    ),
]

# ---------------------------------------------------------------------------
# Live telemetry endpoints (request-time images)
# ---------------------------------------------------------------------------
GRS_STATS = (
    "https://github-readme-stats.vercel.app/api?username=lunalully"
    "&show_icons=true&disable_animations=true&hide=issues&include_all_commits=false&count_private=false"
    "&custom_title=LUNA%20%2F%2F%20GITHUB%20TELEMETRY"
    "&bg_color=0B0C14&title_color=C084FC&text_color=E8E8F0&icon_color=00F5FF&border_color=2A2140"
    "&border_radius=8&rank_icon=github&cache_seconds=1800"
)
GRS_LANGS = (
    "https://github-readme-stats.vercel.app/api/top-langs/?username=lunalully"
    "&layout=compact&disable_animations=true&langs_count=6"
    "&custom_title=LANGUAGES%20%2F%2F%20REPOSITORIES"
    "&bg_color=0B0C14&title_color=C084FC&text_color=E8E8F0&border_color=2A2140&border_radius=8&cache_seconds=1800"
)


def shields_dynamic(url: str, query: str, label: str, color: str, logo: str = "github", logo_color: str = "C084FC") -> str:
    q = quote(label, safe="")
    return (
        "https://img.shields.io/badge/dynamic/json"
        f"?url={quote(url, safe='')}&query={quote(query, safe='')}&label={q}"
        f"&style=flat-square&color={color}&labelColor=101018&logo={logo}&logoColor={logo_color}"
    )


SHIELDS_REPOS = shields_dynamic("https://api.github.com/users/lunalully", "$.public_repos", "PUBLIC REPOS", "A855F7")
SHIELDS_FOLLOWERS = shields_dynamic("https://api.github.com/users/lunalully", "$.followers", "FOLLOWERS", "E040FB", logo_color="E040FB")
SHIELDS_CONTRIB = shields_dynamic(
    "https://github-contributions-api.jogruber.de/v4/lunalully?y=last", "$.total.lastYear", "CONTRIBUTIONS · 1Y", "39FF88", logo="github", logo_color="39FF88"
)


def img(src, w, alt="", h=None, extra=""):
    hs = f' height="{h}"' if h else ""
    ex = f" {extra}" if extra else ""
    return f'<img src="{src}" width="{w}"{hs} alt="{alt}" align="absmiddle"{ex}>'


def badge(n, w=30):
    return f'<img src="assets/badge-0{n}.svg" width="{w}" height="{w}" align="absmiddle" alt="">'


def divider():
    return '<p align="center"><img src="assets/divider.svg" width="846" alt=""></p>'


def clean_assets():
    if os.path.isdir(ASSETS):
        shutil.rmtree(ASSETS)
    os.makedirs(os.path.join(ASSETS, "tech"), exist_ok=True)


def build_svgs():
    build_banner().save("banner.svg")
    pieces.build_divider()
    pieces.build_icons()
    pieces.build_tech_icons()
    pieces.build_dots()
    pieces.build_field_notes()
    pieces.build_footer_ornament()
    shutil.copyfile(os.path.join(ART, "live-feed.gif"), os.path.join(ASSETS, "live-feed.gif"))


def build_readme() -> str:
    L: list[str] = []
    A = L.append
    A("<!-- Profile README for lunalully — generated by tools/build.py. Edit the source there and run `python3 tools/build.py`. -->")
    A("")
    # ------------------------------------------------------------------ hero
    A('<p align="center">')
    A('<img src="assets/banner.svg" width="846" alt="Luna Ferreira Reges — Web / API Security Research. Neon cyberpunk hero banner: a masked kunoichi with mint-green hair stands in front of a violet moon, pagoda, sakura and neon Tokyo skyline, beside the terminal prompt whoami and the title LUNA FERREIRA REGES.">')
    A("</p>")
    A("")
    A('<p align="center">')
    focus = [
        ("assets/dot-violet.svg", "WEB SECURITY"),
        ("assets/dot-green.svg", "API SECURITY"),
        ("assets/dot-orange.svg", "APPSEC"),
        ("assets/dot-magenta.svg", "VULNERABILITY RESEARCH"),
    ]
    A("&nbsp;&nbsp;&nbsp;".join(f'{img(d, 9, "")} <kbd>{label}</kbd>' for d, label in focus))
    A("</p>")
    A("")
    # --------------------------------------------------------------- 01 profile
    A(f"## {badge(1)} 01 // PROFILE")
    A("")
    A("I work with **offensive security**, focusing on **web application penetration testing** and **API security assessments**. "
      "My work covers **authentication and authorization testing**, **attack surface analysis** and **vulnerability research**. "
      "I build custom tools, automate workflows and study how software breaks.")
    A("")
    A("```text")
    A("OS: Linux         MINDSET: Red Team")
    A("FOCUS: Web & API  STATUS: Online")
    A("```")
    A("")
    A("> **Less assumptions. More requests. More evidence.**")
    A("")
    A(divider())
    A("")
    # ---------------------------------------------------------- 02 disciplines
    A(f"## {badge(2)} 02 // SECURITY DISCIPLINES")
    A("")
    for icon, title, bullets in DISCIPLINES:
        A(f"### {img('assets/' + icon, 24, '')} {title}")
        A("")
        for b in bullets:
            A(f"- {b}")
        A("")
    A(divider())
    A("")
    # ------------------------------------------------------- 03 environment
    A(f"## {badge(3)} 03 // TECHNICAL ENVIRONMENT")
    A("")
    for title, items in TECH:
        A(f"### {title}")
        A("")
        chips = [f'{img("assets/tech/" + slug + ".svg", 26, "")} {name}' for slug, name in items]
        A("<p>")
        A("&nbsp;·&nbsp; ".join(chips))
        A("</p>")
        A("")
    A(divider())
    A("")
    # --------------------------------------------------------- 04 research
    A(f"## {badge(4)} 04 // RESEARCH & TOOLING")
    A("")
    for icon, name, url, desc, tags in PROJECTS:
        A(f"### {img('assets/' + icon, 26, '')} {name}")
        A("")
        A(desc)
        A("")
        A(f"{tags} · [{url.replace('https://', '')} →]({url})")
        A("")
    A(divider())
    A("")
    # ----------------------------------------------------- 05 field notes
    A(f"## {badge(5)} 05 // FIELD NOTES")
    A("")
    A("Technical experiments, security assessments, vulnerable environments and everything I learn along the way. "
      "Notes, labs and tooling live in the open on GitHub.")
    A("")
    A(f"[Explore Repositories →]({URL_REPOS})")
    A("")
    A('<p align="center">')
    A('<img src="assets/field-notes.svg" width="846" alt="Neon night shrine street with magenta lanterns, a green café sign and trees; on the right, a blindfolded swordswoman holding a crimson neon blade.">')
    A("</p>")
    A("")
    A(divider())
    A("")
    # ------------------------------------------------------- 06 telemetry (LIVE)
    A(f"## {badge(6)} 06 // TELEMETRY")
    A("")
    A("Live data — the cards and counters below are rendered on demand from the GitHub API; nothing here is hard-coded or snapshotted.")
    A("")
    A('<p align="center">')
    A(f'<img src="{GRS_STATS.replace("&", "&amp;")}" width="468" align="top" alt="Live GitHub stats for lunalully: stars, commits in the last year, pull requests and repositories contributed to">'
      f'<img src="{GRS_LANGS.replace("&", "&amp;")}" width="340" align="top" alt="Live most-used languages across lunalully public repositories">')
    A("</p>")
    A("")
    A('<p align="center">')
    A(f'<img src="{SHIELDS_REPOS.replace("&", "&amp;")}" height="20" alt="Live public repository count (GitHub API)">')
    A("&nbsp;")
    A(f'<img src="{SHIELDS_FOLLOWERS.replace("&", "&amp;")}" height="20" alt="Live follower count (GitHub API)">')
    A("&nbsp;")
    A(f'<img src="{SHIELDS_CONTRIB.replace("&", "&amp;")}" height="20" alt="Live contributions in the last year (GitHub contributions API)">')
    A("</p>")
    A("")
    A('<p align="center">')
    A('<img src="assets/live-feed.gif" width="464" alt="Animated live feed: a cyberpunk operator with mint hair and glowing goggles fires an energy weapon in a neon alley — LIVE FEED // OPERATOR, REC, STREAM 01.">')
    A("</p>")
    A("")
    A('<p align="center"><sub>Stats cards: github-readme-stats · live counters: shields.io dynamic JSON (~2 min cache) · <code>LIVE FEED</code>: local animated loop</sub></p>')
    A("")
    A(divider())
    A("")
    # --------------------------------------------------------- 07 uplink
    A(f"## {badge(7)} 07 // UPLINK")
    A("")
    A('<p align="center">')
    A(f'<a href="{URL_GITHUB}">{img("assets/icon-github.svg", 24, "")} <kbd>GitHub</kbd></a>'
      f'&nbsp;&nbsp;&nbsp;<a href="{URL_LINKEDIN}">{img("assets/icon-linkedin.svg", 24, "")} <kbd>LinkedIn</kbd></a>'
      f'&nbsp;&nbsp;&nbsp;<a href="{URL_PORTFOLIO}">{img("assets/icon-portfolio.svg", 24, "")} <kbd>Portfolio</kbd></a>')
    A("</p>")
    A("")
    A('<p align="center"><img src="assets/footer-ornament.svg" width="846" alt=""></p>')
    A("")
    A('<p align="center"><strong>INDEPENDENT THINKING · TECHNICAL EVIDENCE · OFFENSIVE RESEARCH</strong></p>')
    A("")
    return "\n".join(L)


def build_all():
    clean_assets()
    build_svgs()
    readme = build_readme()
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(readme)
    return readme


if __name__ == "__main__":
    build_all()
    print("assets + README built")
