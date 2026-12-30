#!/usr/bin/env python3
"""validate.py — static + GitHub-rendered checks for the stealth profile README.

Run: python3 tools/validate.py [--online]
Exits non-zero if anything is broken: missing preserved asset, unexpected link
or external image, broken SVG, old neon palette left in a referenced asset,
content regression, missing OPSEC hygiene, stale preview, or (with --online)
a required profile link not responding.
"""
from __future__ import annotations

import base64
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
SVG_NS = "http://www.w3.org/2000/svg"
ALLOWED_TAGS = {"p", "img", "a", "sub", "sup", "strong", "em", "code", "br", "div", "span"}
FORBIDDEN_SVG_TAGS = {"script", "foreignObject", "iframe", "style", "animate", "animateTransform", "animateMotion", "set"}

# Old neon cyberpunk colours that must not survive in any referenced SVG.
OLD_NEON = ["#A855F7", "#E040FB", "#00F5FF", "#39FF88", "#FF9F43", "#C084FC", "#F0ABFC", "#E879F9", "#C026D3", "#8B3DF0", "#7428E0"]

REQUIRED_LINKS = {
    "https://github.com/lunalully",
    "https://github.com/lunalully?tab=repositories",
    "https://github.com/lunalully/lunatic",
    "https://github.com/lunalully/koffuster",
    "https://www.linkedin.com/in/luna-ferreira-reges/",
}
ALLOWED_LINKS = REQUIRED_LINKS

REQUIRED_LOCAL_IMAGES = {
    "assets/banner.svg",
    "assets/field-notes.svg",
    "assets/live-feed.gif",
    "assets/icon-github.svg",
    "assets/icon-linkedin.svg",
}
# Every asset that shipped before the refactor must still exist (nothing removed).
PRESERVED_ASSETS = {
    "assets/badge-01.svg", "assets/badge-02.svg", "assets/badge-03.svg",
    "assets/badge-04.svg", "assets/badge-05.svg", "assets/badge-06.svg",
    "assets/badge-07.svg", "assets/banner.svg", "assets/divider.svg",
    "assets/dot-green.svg", "assets/dot-magenta.svg", "assets/dot-orange.svg",
    "assets/dot-violet.svg", "assets/field-notes.svg", "assets/footer-ornament.svg",
    "assets/icon-api.svg", "assets/icon-appsec.svg", "assets/icon-github.svg",
    "assets/icon-koffuster.svg", "assets/icon-linkedin.svg", "assets/icon-lunatic.svg",
    "assets/icon-offsec.svg", "assets/icon-portfolio.svg", "assets/icon-web.svg",
    "assets/live-feed.gif", "assets/tech/bash.svg", "assets/tech/burp.svg",
    "assets/tech/caido.svg", "assets/tech/c.svg", "assets/tech/docker.svg",
    "assets/tech/ffuf.svg", "assets/tech/github.svg", "assets/tech/git.svg",
    "assets/tech/gobuster.svg", "assets/tech/go.svg", "assets/tech/httpx.svg",
    "assets/tech/javascript.svg", "assets/tech/katana.svg", "assets/tech/linux.svg",
    "assets/tech/nmap.svg", "assets/tech/nuclei.svg", "assets/tech/php.svg",
    "assets/tech/python.svg", "assets/tech/sqlmap.svg", "assets/tech/subfinder.svg",
    "assets/tech/zap.svg",
}
MAIN_IMAGES_WITH_ALT = {"assets/banner.svg", "assets/field-notes.svg", "assets/live-feed.gif"}

SECTION_TITLES = [
    "01 // PROFILE",
    "02 // EXPERTISE",
    "03 // TOOLING",
    "04 // SELECTED WORK",
    "05 // FIELD NOTES",
    "06 // UPLINK",
]
REAL_TEXT = [
    # profile
    "offensive security", "web application penetration testing", "API security assessments",
    "authentication and authorization", "attack surface analysis", "vulnerability research",
    "Less assumptions. More requests. More evidence.",
    # expertise
    "Web Application Security", "authentication & session management", "authorization & access control",
    "IDOR / BOLA", "business logic", "injection", "client-side security",
    "API Security", "REST API security", "endpoint discovery", "authentication & authorization testing",
    "API attack surface analysis",
    "Application Security", "vulnerability assessment", "security testing", "security misconfigurations",
    "JavaScript analysis", "HTTP protocol analysis",
    "Offensive Research", "reconnaissance", "exploitation research", "custom tooling",
    "red team operations", "malware research",
    # tooling
    "Languages", "Python", "Go", "Bash", "C", "JavaScript", "PHP",
    "Web & API", "Burp Suite", "Caido", "OWASP ZAP", "SQLMap", "Nuclei",
    "Reconnaissance", "Nmap", "Subfinder", "httpx", "Katana", "ffuf", "Gobuster",
    "Systems", "Linux", "Docker", "Git", "GitHub",
    # selected work
    "Lunatic", "passive recon", "Passive subdomain reconnaissance written in Go",
    "Certificate Transparency", "web archives", "passive DNS", "asset search engines",
    "never scans, brute-forces, resolves or sends HTTP requests to the target",
    "Koffuster", "active enumeration", "KOF", "six modes in one binary",
    "directory, DNS-over-HTTPS subdomain, vhost", "FUZZ", "S3/GCS bucket", "read-only TFTP checks",
    "It reports enumeration findings and never exploits anything.",
    # field notes + uplink
    "Explore repositories", "Technical experiments, security assessments, vulnerable environments",
    "LinkedIn",
    "INDEPENDENT THINKING · TECHNICAL EVIDENCE · OFFENSIVE RESEARCH",
]

# OPSEC: the README must not expose the full personal name, personal e-mail or old prompt handle.
FORBIDDEN_TEXT = ["Luna Ferreira Reges", "luna@research", "Ferreira Reges"]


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
    if len(words) < 180:
        problems.append(f"too little real selectable text ({len(words)} words)")
    low = visible.lower()
    missing = [s for s in REAL_TEXT if s.lower() not in low]
    if missing:
        problems.append(f"missing real text content: {missing[:6]}")
    missing_titles = [s for s in SECTION_TITLES if s.lower() not in low]
    if missing_titles:
        problems.append(f"missing real section headings: {missing_titles}")

    # OPSEC: no personal identifiers in the visible README / source text.
    for secret in FORBIDDEN_TEXT:
        if secret.lower() in src.lower():
            problems.append(f"OPSEC: exposed personal identifier {secret!r}")
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", visible):
        problems.append("OPSEC: e-mail address found in visible README")

    # links
    md_links = re.findall(r"\]\((https?://[^)\s]+)\)", src)
    all_links = scan.links + md_links
    for href in all_links:
        if href not in ALLOWED_LINKS:
            problems.append(f"unexpected link: {href}")
    miss_links = REQUIRED_LINKS - set(all_links)
    if miss_links:
        problems.append(f"missing required links: {sorted(miss_links)}")

    # images: strictly local (self-contained page, no third-party pixels)
    referenced = set()
    for im in scan.imgs:
        s = im.get("src", "")
        if not s.startswith("assets/") or ".." in s or "://" in s:
            problems.append(f"non-local/unexpected image src: {s[:70]}")
            continue
        if not os.path.isfile(os.path.join(ROOT, s)):
            problems.append(f"missing asset: {s}")
        referenced.add(s)
        if not im.get("width", "").isdigit():
            problems.append(f"local image without integer width: {s}")
        if "alt" not in im:
            problems.append(f"local image without alt attribute: {s}")
        if s in MAIN_IMAGES_WITH_ALT and not im.get("alt", "").strip():
            problems.append(f"main image needs descriptive alt text: {s}")
    missing_req = REQUIRED_LOCAL_IMAGES - referenced
    if missing_req:
        problems.append(f"required local image not referenced in README: {sorted(missing_req)}")

    # all existing assets are preserved; unused legacy assets are allowed
    all_a = set(local_assets())
    missing_assets = PRESERVED_ASSETS - all_a
    if missing_assets:
        problems.append(f"previously existing assets were removed: {sorted(missing_assets)}")
    unreferenced = sorted(all_a - referenced)

    # forbidden constructs
    for bad in ("<style", "<script", "javascript:", "@media", "position:fixed"):
        if bad.lower() in src.lower():
            problems.append(f"forbidden construct in README: {bad}")
    if re.search(r"<[^>]+\sstyle\s*=", src, flags=re.I):
        problems.append("inline style attribute found in README HTML")
    if re.search(r"<table\b", src, flags=re.I):
        problems.append("HTML table found — keep the README table-free for mobile")
    report.append(f"  local images referenced: {len(referenced)}/{len(all_a)} · external embeds: 0 · preserved-but-unused: {len(unreferenced)}")


def check_svgs(problems, report):
    total = embedded = 0
    n_svg = 0
    referenced = {s for s in REQUIRED_LOCAL_IMAGES if s.endswith(".svg")}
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
    # all non-tech generated SVGs (kept legacy ones included) must be free of the old neon palette
    for dp, _, fs in os.walk(ASSETS):
        if os.path.basename(dp) == "tech":
            continue
        for fn in sorted(fs):
            if not fn.endswith(".svg"):
                continue
            fp = os.path.join(dp, fn)
            rel = os.path.relpath(fp, ASSETS)
            up = open(fp, encoding="utf-8").read().upper()
            for old in OLD_NEON:
                if old.upper() in up:
                    problems.append(f"{rel}: old neon palette colour {old} left in asset")
    gif = os.path.join(ASSETS, "live-feed.gif")
    gif_info = ""
    if os.path.exists(gif):
        g = open(gif, "rb").read()
        frames = g.count(b"\x21\xf9\x04") or 0
        gif_info = f" · live-feed.gif {os.path.getsize(gif)/1024:.0f} KB, {len(g)} bytes, ~{frames} frame blocks, header={g[:6]!r}"
        if g[:6] not in (b"GIF89a", b"GIF87a"):
            problems.append("live-feed.gif is not a GIF")
        if frames < 20:
            problems.append(f"live-feed.gif lost its animation ({frames} frame blocks)")
    report.append(f"SVG: {n_svg} files, {total/1024:.1f} KB total · embedded raster payload {embedded/1024:.1f} KB{gif_info}")
    for rel in sorted(referenced):
        fp = os.path.join(ROOT, rel)
        root = ET.fromstring(open(fp, encoding="utf-8").read())
        report.append(f"  used {rel:<28} {root.get('width'):>4}x{root.get('height'):<4} {os.path.getsize(fp)/1024:6.1f} KB")


def check_links_online(problems, report):
    for url in sorted(REQUIRED_LINKS):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (validate.py)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                status = r.status
        except urllib.error.HTTPError as e:
            status = e.code
        except Exception as e:  # noqa: BLE001
            problems.append(f"link unreachable: {url} ({e})")
            report.append(f"  online FAIL {url}")
            continue
        # LinkedIn answers link checkers with 999 (anti-bot); the URL is still valid for humans.
        ok = status == 200 or ("linkedin.com" in url and status in (301, 302, 999))
        report.append(f"  online {status} {url}")
        if not ok:
            problems.append(f"link unhealthy: {url} (status {status})")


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
        "external_img": len(re.findall(r'<img[^>]+src="https?://', h)),
    }
    report.append("GitHub Markdown API rendered HTML: " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    expected = {"h2": 6, "h3": 2, "kbd": 0, "table": 0, "blockquote": 1, "pre": 0, "img": 5, "external_img": 0}
    for key, val in expected.items():
        if counts[key] != val:
            problems.append(f"GitHub rendered {key}={counts[key]} (expected {val})")
    if counts["gif"] < 1:
        problems.append("GitHub rendered HTML lost assets/live-feed.gif")
    for url in REQUIRED_LINKS:
        if f'href="{url}"' not in h:
            problems.append(f"GitHub rendered HTML lost link {url}")
    if "<script" in h:
        problems.append("script found in GitHub rendered HTML")
    if "Luna Ferreira" in h or "luna@research" in h:
        problems.append("OPSEC: personal identifier present in GitHub rendered HTML")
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
        check_links_online(problems, report)
    else:
        report.append("online link check skipped (pass --online to run it)")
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
