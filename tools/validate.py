#!/usr/bin/env python3
"""validate.py — static + GitHub-rendered checks for the redesigned profile.

Run: python3 tools/validate.py [--online]
Exits non-zero if anything is broken: missing local asset, unexpected link or
external host, broken SVG, real-text regressions, stale preview, or (with
--online) a live telemetry endpoint not responding correctly.
"""
from __future__ import annotations

import base64
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
SVG_NS = "http://www.w3.org/2000/svg"
ALLOWED_TAGS = {"p", "img", "kbd", "table", "thead", "tbody", "tr", "th", "td", "a", "sub", "sup", "strong", "em", "code", "br", "div", "span", "h2", "h3"}
FORBIDDEN_SVG_TAGS = {"script", "foreignObject", "iframe", "style", "animate", "animateTransform", "animateMotion", "set"}

OLD_PALETTE = ["#090A0D", "#B78AFF", "#43F59A", "#FFAA55", "#E5E1EA", "#96909F"]

LIVE_IMG_PREFIXES = (
    "https://github-readme-stats.vercel.app/",
    "https://img.shields.io/",
)
REQUIRED_LIVE_IMAGES = {
    "grs_stats": "https://github-readme-stats.vercel.app/api?username=lunalully",
    "grs_langs": "https://github-readme-stats.vercel.app/api/top-langs/?username=lunalully",
    "shields_repos": "https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Fusers%2Flunalully",
    "shields_followers": "https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Fusers%2Flunalully",
    "shields_contrib": "https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fgithub-contributions-api.jogruber.de%2Fv4%2Flunalully",
}

REQUIRED_LINKS = {
    "https://github.com/lunalully",
    "https://github.com/lunalully?tab=repositories",
    "https://github.com/lunalully/lunatic",
    "https://github.com/lunalully/koffuster",
    "https://www.linkedin.com/in/luna-ferreira-reges/",
    "https://lunalully.github.io/Cybersecurity-Portifolio/",
}
ALLOWED_LINKS = REQUIRED_LINKS

SECTION_TITLES = [
    "01 // PROFILE", "02 // SECURITY DISCIPLINES", "03 // TECHNICAL ENVIRONMENT", "04 // RESEARCH & TOOLING",
    "05 // FIELD NOTES", "06 // TELEMETRY", "07 // UPLINK",
]
REAL_TEXT = [
    "offensive security", "web application penetration testing", "API security assessments",
    "authentication and authorization testing", "attack surface analysis", "vulnerability research",
    "Less assumptions. More requests. More evidence.",
    "WEB APPLICATION SECURITY", "Authentication & Session Management", "Authorization & Access Control", "IDOR / BOLA",
    "Business Logic Vulnerabilities", "Injection Attacks", "Client-Side Security",
    "API SECURITY", "REST API Security", "Endpoint Discovery", "Authentication Testing", "Authorization Testing", "API Attack Surface Analysis",
    "APPLICATION SECURITY", "Vulnerability Assessment", "Security Testing", "Security Misconfigurations", "JavaScript Analysis", "HTTP Protocol Analysis",
    "OFFENSIVE RESEARCH", "Reconnaissance", "Exploitation Research", "Custom Tooling", "Red Team Operations", "Malware Research",
    "LANGUAGES & SCRIPTING", "Python", "Go", "Bash", "JavaScript", "PHP", "WEB & API TESTING", "Burp Suite", "Caido", "OWASP ZAP",
    "SQLMap", "Nuclei", "RECONNAISSANCE", "Nmap", "Subfinder", "httpx", "Katana", "ffuf", "Gobuster",
    "SYSTEMS & INFRASTRUCTURE", "Linux", "Docker", "Git", "GitHub",
    "Lunatic", "Koffuster", "passive recon", "active enumeration", "Explore Repositories",
    "Technical experiments, security assessments, vulnerable environments",
    "Live data — the cards and counters below are rendered on demand from the GitHub API", "LIVE FEED", "LinkedIn", "Portfolio",
    "INDEPENDENT THINKING · TECHNICAL EVIDENCE · OFFENSIVE RESEARCH",
]


class ReadmeScan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.problems = []
        self.imgs = []
        self.links = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in ALLOWED_TAGS:
            self.problems.append(f"unexpected tag <{tag}> in README")
        if tag == "img":
            self.imgs.append(a)
        if tag == "a":
            self.links.append(a.get("href", ""))
        for k, v in a.items():
            kl = k.lower()
            if kl.startswith("on") or kl == "style":
                self.problems.append(f"forbidden attribute {k} on <{tag}>")
        if tag not in ("img", "br", "hr", "meta", "link"):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in ("img", "br", "hr"):
            return
        if not self.stack or self.stack[-1] != tag:
            self.problems.append(f"mismatched closing tag </{tag}> (stack: {self.stack[-3:]})")
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                if self.stack:
                    self.stack.pop()
        else:
            self.stack.pop()


def strip_visible_text(md: str) -> str:
    t = re.sub(r"<!--.*?-->", " ", md, flags=re.S)
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"[#*`>_|]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def local_assets():
    out = []
    for dp, _, fs in os.walk(ASSETS):
        for f in fs:
            if f.endswith((".svg", ".gif", ".png", ".webp")):
                out.append("assets/" + os.path.relpath(os.path.join(dp, f), ASSETS).replace(os.sep, "/"))
    return sorted(out)


def check_readme(problems, report):
    src = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    scan = ReadmeScan()
    scan.feed(src)
    problems.extend(scan.problems)
    if scan.stack:
        problems.append(f"unclosed tags in README: {scan.stack}")
    visible = strip_visible_text(src)
    words = visible.split()
    report.append(f"README: {len(src.splitlines())} lines, {len(scan.imgs)} images, ~{len(words)} words of real visible text")
    if len(words) < 200:
        problems.append(f"too little real selectable text ({len(words)} words)")
    low = visible.lower()
    missing = [s for s in REAL_TEXT if s.lower() not in low]
    if missing:
        problems.append(f"missing real text content: {missing[:6]}")
    missing_titles = [s for s in SECTION_TITLES if s.lower() not in low]
    if missing_titles:
        problems.append(f"missing real section headings: {missing_titles}")
    # links
    md_links = re.findall(r"\]\((https?://[^)\s]+)\)", src)
    all_links = scan.links + md_links
    for href in all_links:
        if href not in ALLOWED_LINKS:
            problems.append(f"unexpected link: {href}")
    miss_links = REQUIRED_LINKS - set(all_links)
    if miss_links:
        problems.append(f"missing required links: {sorted(miss_links)}")
    # images: local + allow-listed live telemetry images
    referenced = set()
    live_urls = []
    for im in scan.imgs:
        s = im.get("src", "")
        if s.startswith("assets/"):
            if ".." in s or "://" in s:
                problems.append(f"bad local src: {s!r}")
                continue
            if not os.path.isfile(os.path.join(ROOT, s)):
                problems.append(f"missing asset: {s}")
            referenced.add(s)
            if not im.get("width", "").isdigit():
                problems.append(f"local image without integer width: {s}")
            if "alt" not in im:
                problems.append(f"local image without alt: {s}")
        elif s.startswith("https://"):
            if not s.startswith(LIVE_IMG_PREFIXES):
                problems.append(f"external image from unexpected host: {s[:70]}")
                continue
            if "alt" not in im or not im.get("alt"):
                problems.append(f"external image without alt: {s[:60]}")
            live_urls.append(s)
        else:
            problems.append(f"non-local/unexpected image src: {s[:70]}")
    for key, prefix in REQUIRED_LIVE_IMAGES.items():
        if not any(u.startswith(prefix) for u in live_urls):
            problems.append(f"missing live telemetry image: {key}")
    # all local raster/svg assets must be referenced (except none)
    all_a = local_assets()
    unused = [a for a in all_a if a not in referenced]
    if unused:
        problems.append(f"unreferenced local assets: {unused}")
    # forbidden constructs
    for bad in ("<style", "<script", "javascript:", "@media", "position:fixed"):
        if bad.lower() in src.lower():
            problems.append(f"forbidden construct in README: {bad}")
    if re.search(r"<[^>]+\sstyle\s*=", src, flags=re.I):
        problems.append("inline style attribute found in README HTML")
    if "<table" in src.lower():
        problems.append("HTML table found — telemetry is now live cards, keep the README table-free for mobile")
    report.append(f"  local assets referenced: {len(referenced)}/{len(all_a)} · live images: {len(live_urls)}")
    report.append(f"  live URLs: {[u.split('?')[0].replace('https://','') for u in live_urls]}")


def check_svgs(problems, report):
    total = embedded = 0
    n_svg = 0
    for dp, _, fs in os.walk(ASSETS):
        for fn in sorted(fs):
            if not fn.endswith(".svg"):
                continue
            n_svg += 1
            fp = os.path.join(dp, fn)
            rel = os.path.relpath(fp, ASSETS)
            raw = open(fp, encoding="utf-8").read()
            size = os.path.getsize(fp)
            total += size
            try:
                root = ET.fromstring(raw)
            except ET.ParseError as e:
                problems.append(f"{rel}: XML parse error: {e}")
                continue
            if root.tag != f"{{{SVG_NS}}}svg":
                problems.append(f"{rel}: root is not SVG")
            for attr in ("width", "height", "viewBox"):
                if not root.get(attr):
                    problems.append(f"{rel}: missing {attr}")
            w, h, vb = root.get("width"), root.get("height"), root.get("viewBox")
            if w and h and vb and vb != f"0 0 {w} {h}":
                problems.append(f"{rel}: viewBox {vb} != width/height {w}x{h}")
            titles = root.findall(f"{{{SVG_NS}}}title")
            if not titles or not (titles[0].text or "").strip():
                problems.append(f"{rel}: missing <title>")
            ids = set()
            for el in root.iter():
                tag = el.tag.split("}")[-1]
                if tag in FORBIDDEN_SVG_TAGS:
                    problems.append(f"{rel}: forbidden element <{tag}>")
                if el.get("id"):
                    if el.get("id") in ids:
                        problems.append(f"{rel}: duplicate id {el.get('id')}")
                    ids.add(el.get("id"))
                for k, v in el.attrib.items():
                    kk = k.split("}")[-1]
                    if kk.lower().startswith("on"):
                        problems.append(f"{rel}: event handler {kk}")
                    if kk == "href" and v.startswith("data:image/"):
                        mime_ok = v.split(";", 1)[0] in ("data:image/webp", "data:image/png", "data:image/jpeg")
                        if not mime_ok:
                            problems.append(f"{rel}: unexpected data URI type")
                            continue
                        try:
                            decoded = base64.b64decode(v.split(",", 1)[1], validate=True)
                            embedded += len(decoded)
                            ok = (decoded[:4] == b"RIFF" and decoded[8:12] == b"WEBP") or decoded[:8] == b"\x89PNG\r\n\x1a\n" or decoded[:3] == b"\xff\xd8\xff"
                            if not ok:
                                problems.append(f"{rel}: embedded payload is not WebP/PNG/JPEG")
                        except Exception as e:  # noqa: BLE001
                            problems.append(f"{rel}: bad data URI ({e})")
                    elif kk == "href" and v and not v.startswith("#"):
                        problems.append(f"{rel}: external href {v[:60]}")
                    if kk != "href" and ("http://" in v or "https://" in v) and "www.w3.org" not in v:
                        problems.append(f"{rel}: external URL in {kk}: {v[:60]}")
            for ref in set(re.findall(r"url\(#([^)]+)\)", raw)) | set(re.findall(r'href="#([^"]+)"', raw)):
                if ref not in ids:
                    problems.append(f"{rel}: unresolved reference #{ref}")
            up = raw.upper()
            for old in OLD_PALETTE:
                if old.upper() in up:
                    problems.append(f"{rel}: old palette colour {old} still present")
    gif = os.path.join(ASSETS, "live-feed.gif")
    gif_info = ""
    if os.path.exists(gif):
        g = open(gif, "rb").read()
        frames = g.count(b"\x21\xf9\x04") or 0
        gif_info = f" · live-feed.gif {os.path.getsize(gif)/1024:.0f} KB, {len(g)} bytes, ~{frames} frame blocks, header={g[:6]!r}"
        if g[:6] not in (b"GIF89a", b"GIF87a"):
            problems.append("live-feed.gif is not a GIF")
    report.append(f"SVG: {n_svg} files, {total/1024:.1f} KB total · embedded raster payload {embedded/1024:.1f} KB{gif_info}")
    for dp, _, fs in os.walk(ASSETS):
        for fn in sorted(fs):
            if fn.endswith(".svg") and (dp == ASSETS or "/tech" in dp):
                fp = os.path.join(dp, fn)
                root = ET.fromstring(open(fp, encoding="utf-8").read())
                rel = os.path.relpath(fp, ASSETS)
                if not rel.startswith("tech/"):
                    report.append(f"  svg {rel:<22} {root.get('width'):>4}x{root.get('height'):<4} {os.path.getsize(fp)/1024:6.1f} KB")


def check_online(problems, report):
    raw = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    srcs = re.findall(r'<img src="(https://[^"]+)"', raw)
    seen = set()
    for s in srcs:
        s = s.replace("&amp;", "&")
        if s in seen:
            continue
        seen.add(s)
        try:
            req = urllib.request.Request(s, headers={"User-Agent": "Mozilla/5.0 (validate.py)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                ct = r.headers.get("Content-Type", "")
                body = r.read(400000).decode("utf-8", "replace")
                ok = r.status == 200 and "image/svg" in ct and "<svg" in body
                title = re.search(r"<title>([^<]*)</title>", body)
                name = s.split("?")[0].replace("https://", "")
                if not ok:
                    problems.append(f"live image unhealthy: {name} (status {r.status}, {ct})")
                report.append(f"  online {r.status} {ct.split(';')[0]:<15} {name:<48} {('· ' + title.group(1)[:48]) if title else ''}")
                if "github-readme-stats" in s and ("Maximum retry" in body or "Something went wrong" in body):
                    problems.append(f"github-readme-stats returned an error card for {name}")
        except Exception as e:  # noqa: BLE001
            problems.append(f"live image failed: {s[:80]} ({e})")


def check_rendered_github_html(problems, report):
    cache = os.path.join(ROOT, "preview", "github-rendered.html")
    if not os.path.exists(cache):
        report.append("rendered GitHub HTML: (not generated yet — run tools/preview.py)")
        return
    h = open(cache, encoding="utf-8").read()
    counts = {
        "h2": len(re.findall(r"<h2\b", h)), "h3": len(re.findall(r"<h3\b", h)),
        "kbd": len(re.findall(r"<kbd>", h)), "table": len(re.findall(r"<table\b", h)),
        "blockquote": len(re.findall(r"<blockquote>", h)), "pre": len(re.findall(r"<pre\b", h)),
        "img": len(re.findall(r"<img\b", h)),
        "gif": len(re.findall(r'assets/live-feed\.gif', h)),
        "grs": len(re.findall(r"github-readme-stats\.vercel\.app", h)),
        "shields": len(re.findall(r"img\.shields\.io", h)),
    }
    report.append("GitHub Markdown API rendered HTML: " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    if counts["h2"] != 7:
        problems.append(f"GitHub rendered {counts['h2']} <h2> (expected 7)")
    if counts["h3"] != 10:
        problems.append(f"GitHub rendered {counts['h3']} <h3> (expected 10)")
    if counts["kbd"] != 7:
        problems.append(f"GitHub rendered {counts['kbd']} <kbd> (expected 7)")
    if counts["table"] != 0:
        problems.append("GitHub rendered an HTML table (expected none)")
    if counts["gif"] < 1:
        problems.append("GitHub rendered HTML lost assets/live-feed.gif")
    if counts["grs"] < 2:
        problems.append("GitHub rendered HTML lost github-readme-stats cards")
    if counts["shields"] < 3:
        problems.append("GitHub rendered HTML lost shields.io badges")
    for url in REQUIRED_LINKS:
        if f'href="{url}"' not in h:
            problems.append(f"GitHub rendered HTML lost link {url}")
    if "<script" in h:
        problems.append("script found in GitHub rendered HTML")
    if os.path.getmtime(cache) + 2 < os.path.getmtime(os.path.join(ROOT, "README.md")):
        problems.append("preview/github-rendered.html is older than README.md — re-run tools/preview.py")


def main() -> int:
    problems: list[str] = []
    report: list[str] = []
    online = "--online" in sys.argv
    check_readme(problems, report)
    check_svgs(problems, report)
    check_rendered_github_html(problems, report)
    if online:
        check_online(problems, report)
    else:
        report.append("online live-endpoint check skipped (pass --online to run it)")
    print("\n".join(report))
    print()
    if problems:
        print(f"FAILED ({len(problems)} problem(s)):")
        for x in problems:
            print("  -", x)
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
