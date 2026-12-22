#!/usr/bin/env python3
"""validate.py — static checks for README.md, local SVG assets and telemetry.

Run: python3 tools/validate.py
Exits non-zero if anything is broken (missing asset, bad link, malformed SVG,
unresolved reference, forbidden element, layout line wider than 846px, ...).
"""
from __future__ import annotations

import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANVAS = 846
REQUIRED_LINKS = {
    "https://github.com/lunalully?tab=repositories",
    "https://github.com/lunalully/lunatic",
    "https://github.com/lunalully/koffuster",
    "https://www.linkedin.com/in/luna-ferreira-reges/",
    "https://lunalully.github.io/Cybersecurity-Portifolio/",
}
ALLOWED_LINKS = REQUIRED_LINKS | {
    "https://github.com/lunalully",
}
SVG_NS = "http://www.w3.org/2000/svg"
FORBIDDEN_TAGS = {"script", "foreignObject", "iframe", "style", "animate", "animateTransform", "animateMotion", "set"}


class ReadmeParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.imgs = []
        self.links = []
        self.problems = []
        self.blocks = []  # list of paragraphs; each paragraph = list of lines; line = list of img dicts + gap flag
        self._p = None
        self._line = None
        self._pending_gap = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if tag == "p":
            self._p = []
            self._line = []
        elif tag == "br" and self._p is not None:
            self._p.append(self._line)
            self._line = []
            self._pending_gap = False
        elif tag == "img":
            self.imgs.append(a)
            if self._line is not None:
                if self._line and self._pending_gap:
                    self._line.append({"__gap__": True})
                self._line.append(a)
                self._pending_gap = False
        elif tag == "a":
            self.links.append(a.get("href", ""))
        elif tag in ("script", "style", "iframe", "object", "embed", "form", "input"):
            self.problems.append(f"forbidden tag <{tag}> in README")
        for k in a:
            if k.lower().startswith("on"):
                self.problems.append(f"event handler attribute {k} in README")
            if k.lower() == "style":
                self.problems.append("inline style attribute in README")

    def handle_endtag(self, tag):
        if tag == "p" and self._p is not None:
            if self._line:
                self._p.append(self._line)
            self.blocks.append(self._p)
            self._p = None
            self._line = None
            self._pending_gap = False

    def handle_data(self, data):
        # GitHub renders whitespace between inline images as a 4px gap; we
        # deliberately use NO whitespace between images that share a line.
        if self._p is not None and data.strip():
            self.problems.append(f"visible stray text in README flow: {data.strip()[:40]!r}")
        if self._line is not None and data and self._line:
            # white-space after an image is only a problem if another image
            # follows on the same line (before <br> it is harmless)
            self._pending_gap = True


def check_readme(problems, report):
    path = os.path.join(ROOT, "README.md")
    src = open(path, encoding="utf-8").read()
    p = ReadmeParser()
    p.feed(src)
    problems.extend(p.problems)
    # HTMLParser is lenient: also verify balanced <p> tags textually
    if src.count("<p ") != src.count("</p>"):
        problems.append("unbalanced <p> tags")
    if src.count("<a ") != src.count("</a>"):
        problems.append("unbalanced <a> tags")
    report.append(f"README: {len(p.blocks)} paragraphs, {len(p.imgs)} images, {len(p.links)} links")
    # links
    for href in p.links:
        if href not in ALLOWED_LINKS:
            problems.append(f"unexpected link: {href}")
    required = REQUIRED_LINKS
    missing = required - set(p.links)
    if missing:
        problems.append(f"missing required links: {sorted(missing)}")
    # images
    referenced = []
    for im in p.imgs:
        s = im.get("src", "")
        if not s.startswith("assets/") or ".." in s or "://" in s:
            problems.append(f"non-local image src: {s!r}")
            continue
        if not os.path.isfile(os.path.join(ROOT, s)):
            problems.append(f"missing asset: {s}")
        if not im.get("alt"):
            problems.append(f"missing alt text: {s}")
        if not im.get("width", "").isdigit():
            problems.append(f"missing integer width: {s}")
        if im.get("align") != "top":
            problems.append(f"image without align=top: {s}")
        referenced.append(s)
    # layout: each <br>-separated line must fit the 846px column
    for bi, block in enumerate(p.blocks):
        for li, line in enumerate(block):
            imgs = [x for x in line if "__gap__" not in x]
            gaps = sum(1 for x in line if "__gap__" in x)
            w = sum(int(x["width"]) for x in imgs) + 4 * gaps
            names = ", ".join(x["src"].split("/")[-1] for x in imgs)
            if w > CANVAS:
                problems.append(f"block {bi} line {li} is {w}px wide (> {CANVAS}): {names}")
            if gaps:
                problems.append(f"block {bi} line {li} has whitespace gap(s) between images: {names}")
            report.append(f"  line {w:>3}px  {names}")
    unused = sorted(
        f"assets/{f}" for f in os.listdir(os.path.join(ROOT, "assets"))
        if f.endswith(".svg") and f"assets/{f}" not in referenced
    )
    if unused:
        report.append("standalone/unreferenced assets (expected: marker.svg only): " + ", ".join(unused))
        for u in unused:
            if u != "assets/marker.svg":
                problems.append(f"unexpected unreferenced asset: {u}")


def check_svgs(problems, report):
    adir = os.path.join(ROOT, "assets")
    total = 0
    for fn in sorted(os.listdir(adir)):
        if not fn.endswith(".svg"):
            continue
        fp = os.path.join(adir, fn)
        raw = open(fp, encoding="utf-8").read()
        size = os.path.getsize(fp)
        total += size
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as e:
            problems.append(f"{fn}: XML parse error: {e}")
            continue
        if root.tag != f"{{{SVG_NS}}}svg":
            problems.append(f"{fn}: root is not an SVG element")
        for a in ("width", "height", "viewBox"):
            if not root.get(a):
                problems.append(f"{fn}: missing {a}")
        vb = root.get("viewBox", "")
        w, h = root.get("width"), root.get("height")
        if vb and w and h and vb != f"0 0 {w} {h}":
            problems.append(f"{fn}: viewBox {vb} does not match {w}x{h}")
        titles = root.findall(f"{{{SVG_NS}}}title")
        if not titles or not (titles[0].text or "").strip():
            problems.append(f"{fn}: missing <title>")
        ids = set()
        for el in root.iter():
            tag = el.tag.split("}")[-1]
            if tag in FORBIDDEN_TAGS:
                problems.append(f"{fn}: forbidden element <{tag}>")
            if el.get("id"):
                if el.get("id") in ids:
                    problems.append(f"{fn}: duplicate id {el.get('id')}")
                ids.add(el.get("id"))
            for k, v in el.attrib.items():
                kk = k.split("}")[-1]
                if kk.lower().startswith("on"):
                    problems.append(f"{fn}: event handler {kk}")
                if kk == "href" and v and not v.startswith("#"):
                    problems.append(f"{fn}: external href {v[:60]}")
                if "http://" in v or "https://" in v:
                    if "www.w3.org" not in v:
                        problems.append(f"{fn}: external URL in attribute {kk}: {v[:60]}")
        for ref in set(re.findall(r"url\(#([^)]+)\)", raw)) | set(re.findall(r'href="#([^"]+)"', raw)):
            if ref not in ids:
                problems.append(f"{fn}: unresolved reference #{ref}")
        # parseable numbers sanity
        report.append(f"  svg {fn:<28} {w:>4}x{h:<4} {size/1024:6.1f} KB  ids={len(ids)}")
    report.append(f"SVG total: {total/1024:.1f} KB")


def check_telemetry(problems, report):
    d = json.load(open(os.path.join(ROOT, "data", "telemetry.json"), encoding="utf-8"))
    prof, act, lang = d["profile"], d["activity"], d["languages"]
    if d.get("username") != "lunalully":
        problems.append("telemetry username mismatch")
    if len(act.get("weeks", [])) != 53:
        problems.append(f"telemetry weeks != 53 ({len(act.get('weeks', []))})")
    pct = sum(i["pct"] for i in lang["items"])
    if not (98.5 <= pct <= 101.5):
        problems.append(f"language percentages sum to {pct}")
    if not prof.get("public_repos") or not isinstance(prof.get("stars"), int):
        problems.append("telemetry profile numbers missing")
    raw = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    if str(act["commits"]) not in raw and f"{act['commits']} commits" not in raw:
        # numbers live in SVG alt text
        for token in (str(act["commits"]), str(prof["public_repos"]), str(prof["stars"])):
            if token not in raw:
                problems.append(f"telemetry value {token} missing from README alt text (stale build?)")
    report.append(
        f"telemetry: updated {d['updated_at']} | repos {prof['public_repos']} stars {prof['stars']} "
        f"forks {prof['forks']} | commits(1y) {act['commits']} contributions(1y) {act['contributions']} | "
        + ", ".join(f"{i['name']} {i['pct']}%" for i in lang["items"])
    )
    if not re.match(r"^\d{4}-\d{2}-\d{2}T", d["updated_at"]):
        problems.append("telemetry updated_at malformed")


def main() -> int:
    problems: list[str] = []
    report: list[str] = []
    check_readme(problems, report)
    check_svgs(problems, report)
    check_telemetry(problems, report)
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
