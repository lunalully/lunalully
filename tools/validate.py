#!/usr/bin/env python3
"""validate.py — static + rendered-HTML checks for the redesigned profile.

Run: python3 tools/validate.py
Exits non-zero if anything is broken or if the README drifts from the design
rules (real selectable text, local refs, palette, telemetry, mobile-safe tables).
"""
from __future__ import annotations

import base64
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
SVG_NS = "http://www.w3.org/2000/svg"
ALLOWED_TAGS = {"p", "img", "kbd", "table", "thead", "tbody", "tr", "th", "td", "a", "sub", "sup", "strong", "em", "code", "br", "div", "span", "h2", "h3"}
FORBIDDEN_SVG_TAGS = {"script", "foreignObject", "iframe", "style", "animate", "animateTransform", "animateMotion", "set"}

NEW_PALETTE = ["#08090D", "#101018", "#A855F7", "#E040FB", "#00F5FF", "#39FF88", "#FF9F43", "#E8E8F0"]
OLD_PALETTE = ["#090A0D", "#B78AFF", "#43F59A", "#FFAA55", "#E5E1EA", "#96909F"]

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
    # profile
    "offensive security", "web application penetration testing", "API security assessments",
    "authentication and authorization testing", "attack surface analysis", "vulnerability research",
    "Less assumptions. More requests. More evidence.",
    # disciplines
    "WEB APPLICATION SECURITY", "Authentication & Session Management", "Authorization & Access Control", "IDOR / BOLA",
    "Business Logic Vulnerabilities", "Injection Attacks", "Client-Side Security",
    "API SECURITY", "REST API Security", "Endpoint Discovery", "Authentication Testing", "Authorization Testing", "API Attack Surface Analysis",
    "APPLICATION SECURITY", "Vulnerability Assessment", "Security Testing", "Security Misconfigurations", "JavaScript Analysis", "HTTP Protocol Analysis",
    "OFFENSIVE RESEARCH", "Reconnaissance", "Exploitation Research", "Custom Tooling", "Red Team Operations", "Malware Research",
    # environment
    "LANGUAGES & SCRIPTING", "Python", "Go", "Bash", "JavaScript", "PHP", "WEB & API TESTING", "Burp Suite", "Caido", "OWASP ZAP",
    "SQLMap", "Nuclei", "RECONNAISSANCE", "Nmap", "Subfinder", "httpx", "Katana", "ffuf", "Gobuster",
    "SYSTEMS & INFRASTRUCTURE", "Linux", "Docker", "Git", "GitHub",
    # research + notes + uplink
    "Lunatic", "Koffuster", "passive recon", "active enumeration", "Explore Repositories",
    "Technical experiments, security assessments, vulnerable environments", "LinkedIn", "Portfolio",
    "INDEPENDENT THINKING · TECHNICAL EVIDENCE · OFFENSIVE RESEARCH",
]


class ReadmeScan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.problems = []
        self.imgs = []
        self.links = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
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
            if kl == "src" and tag == "img" and not (v or "").startswith("assets/") and not (v or "").startswith("tech/"):
                # images inside assets/tech use full path assets/tech/...
                self.problems.append(f"non-local image src: {v}")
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


def check_readme(problems, report):
    path = os.path.join(ROOT, "README.md")
    src = open(path, encoding="utf-8").read()
    scan = ReadmeScan()
    scan.feed(src)
    problems.extend(scan.problems)
    if scan.stack:
        problems.append(f"unclosed tags in README: {scan.stack}")
    visible = strip_visible_text(src)
    words = visible.split()
    report.append(f"README: {len(src.splitlines())} lines, {len(scan.imgs)} images, ~{len(words)} words of real visible text")
    if len(words) < 220:
        problems.append(f"too little real selectable text ({len(words)} words) — README must not be an image")
    low = visible.lower()
    missing = [s for s in REAL_TEXT if s.lower() not in low]
    if missing:
        problems.append(f"missing real text content: {missing[:6]}")
    missing_titles = [s for s in SECTION_TITLES if s.lower() not in low]
    if missing_titles:
        problems.append(f"missing real section headings: {missing_titles}")
    # links (raw HTML <a href> + Markdown [text](url))
    md_links = re.findall(r"\]\((https?://[^)\s]+)\)", src)
    all_links = scan.links + md_links
    for href in all_links:
        if href not in ALLOWED_LINKS:
            problems.append(f"unexpected link: {href}")
    miss_links = REQUIRED_LINKS - set(all_links)
    if miss_links:
        problems.append(f"missing required links: {sorted(miss_links)}")
    # images
    referenced = set()
    for im in scan.imgs:
        s = im.get("src", "")
        if not s.startswith("assets/") or ".." in s or "://" in s:
            problems.append(f"non-local image src: {s!r}")
            continue
        fp = os.path.join(ROOT, s)
        if not os.path.isfile(fp):
            problems.append(f"missing asset: {s}")
        referenced.add(s)
        if "alt" not in im:
            problems.append(f"image without alt attribute: {s}")
        if not im.get("width", "").isdigit():
            problems.append(f"image without integer width: {s}")
    # media queries / inline css should never appear
    for bad in ("<style", "style=", "<script", "javascript:", "@media", "position:fixed"):
        if bad.lower() in src.lower():
            problems.append(f"forbidden construct in README: {bad}")
    # tables: keep them tiny for mobile
    tables = re.findall(r"<table.*?</table>", src, flags=re.S)
    if len(tables) > 1:
        problems.append(f"too many HTML tables ({len(tables)}) — mobile risk")
    for t in tables:
        cols = len(re.findall(r"<th\b|<td\b", t.split("</tr>")[0]))
        if cols > 4:
            problems.append(f"table with {cols} columns — too wide for mobile")
    # every asset must be referenced
    all_assets = sorted(
        "assets/" + os.path.relpath(os.path.join(dp, f), ASSETS).replace(os.sep, "/")
        for dp, _, fs in os.walk(ASSETS) for f in fs if f.endswith(".svg")
    )
    unused = [a for a in all_assets if a not in referenced]
    if unused:
        problems.append(f"unreferenced assets: {unused}")
    report.append(f"  real-text excerpt: {visible[:150]}…")
    report.append(f"  local assets referenced: {len(referenced)} / {len(all_assets)}")


def check_svgs(problems, report):
    total = 0
    embedded = 0
    for dp, _, fs in os.walk(ASSETS):
        for fn in sorted(fs):
            if not fn.endswith(".svg"):
                continue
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
                    if kk == "href":
                        if v.startswith("data:image/"):
                            mime_ok = v.split(";", 1)[0] in ("data:image/webp", "data:image/png", "data:image/jpeg")
                            if not mime_ok:
                                problems.append(f"{rel}: unexpected data URI type")
                            try:
                                b64 = v.split(",", 1)[1]
                                decoded = base64.b64decode(b64, validate=True)
                                embedded += len(decoded)
                                if not (decoded[:4] == b"RIFF" and decoded[8:12] == b"WEBP") and decoded[:8] != b"\x89PNG\r\n\x1a\n":
                                    problems.append(f"{rel}: embedded image payload is not WebP/PNG")
                            except Exception as e:  # noqa: BLE001
                                problems.append(f"{rel}: bad data URI ({e})")
                        elif v and not v.startswith("#"):
                            problems.append(f"{rel}: external href {v[:60]}")
                    if kk != "href" and ("http://" in v or "https://" in v):
                        if "www.w3.org" not in v:
                            problems.append(f"{rel}: external URL in {kk}: {v[:60]}")
            for ref in set(re.findall(r"url\(#([^)]+)\)", raw)) | set(re.findall(r'href="#([^"]+)"', raw)):
                if ref not in ids:
                    problems.append(f"{rel}: unresolved reference #{ref}")
            up = raw.upper()
            for old in OLD_PALETTE:
                if old.upper() in up:
                    problems.append(f"{rel}: old palette colour {old} still present")
            report.append(f"  svg {rel:<26} {w:>4}x{h:<4} {size/1024:6.1f} KB")
    report.append(f"SVG total: {total/1024:.1f} KB · embedded raster payload: {embedded/1024:.1f} KB")
    # palette usage on the flagship banner
    banner = open(os.path.join(ASSETS, "banner.svg"), encoding="utf-8").read().upper()
    absent = [c for c in NEW_PALETTE if c.upper() not in banner]
    if absent:
        report.append(f"note: banner.svg does not literally use {absent} (may be blended)")


def check_telemetry(problems, report):
    d = json.load(open(os.path.join(ROOT, "data", "telemetry.json"), encoding="utf-8"))
    prof, act, lang = d["profile"], d["activity"], d["languages"]
    if d.get("username") != "lunalully":
        problems.append("telemetry username mismatch")
    if len(act.get("weeks", [])) != 53:
        problems.append("telemetry weeks != 53")
    pct = sum(i["pct"] for i in lang["items"])
    if not (98.5 <= pct <= 101.5):
        problems.append(f"language percentages sum to {pct}")
    raw = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    needed = [str(act["commits"]), str(prof["public_repos"]), str(prof["stars"]), str(prof["forks"]), d["updated_at"][:10]]
    needed += [f"{i['pct']:.1f}%" for i in lang["items"]]
    for token in needed:
        if token not in raw:
            problems.append(f"README out of sync with telemetry.json (missing {token}) — run tools/build.py")
    report.append(
        f"telemetry {d['updated_at']}: commits(1y) {act['commits']} · repos {prof['public_repos']} · stars {prof['stars']} · forks {prof['forks']} · "
        + ", ".join(f"{i['name']} {i['pct']}%" for i in lang["items"])
    )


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
    }
    report.append("GitHub Markdown API rendered HTML: " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    if counts["h2"] != 7:
        problems.append(f"GitHub rendered {counts['h2']} <h2> headings (expected 7)")
    if counts["h3"] != 10:
        problems.append(f"GitHub rendered {counts['h3']} <h3> sub-headings (expected 10)")
    if counts["kbd"] != 7:
        problems.append(f"GitHub rendered {counts['kbd']} <kbd> chips (expected 4)")
    if counts["table"] != 1:
        problems.append(f"GitHub rendered {counts['table']} tables (expected 1)")
    for url in REQUIRED_LINKS:
        if f'href="{url}"' not in h:
            problems.append(f"GitHub rendered HTML lost link {url}")
    for bad in ("style=", "<script"):
        if bad in h and bad == "<script":
            problems.append("script found in GitHub rendered HTML")
    if os.path.getmtime(cache) + 2 < os.path.getmtime(os.path.join(ROOT, "README.md")):
        problems.append("preview/github-rendered.html is older than README.md — re-run tools/preview.py")


def main() -> int:
    problems: list[str] = []
    report: list[str] = []
    check_readme(problems, report)
    check_svgs(problems, report)
    check_telemetry(problems, report)
    check_rendered_github_html(problems, report)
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
