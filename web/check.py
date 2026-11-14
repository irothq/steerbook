#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Checks web/dist/ (standard library only). Exit code 1 and readable messages on any problem.

    python3 web/build.py && python3 web/check.py
"""

from __future__ import annotations

import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402  (constants only: BASE, GITHUB, LEGAL, LANGS, PAGES)

DIST = HERE / "dist"
BASE, GITHUB = build.BASE, build.GITHUB
LEGAL_URLS = {u for d in build.LEGAL.values() for u in d.values()}
TITLE = (30, 60)
DESC = (70, 160)

errors: list[str] = []


def err(where: str, msg: str):
    errors.append(f"{where}: {msg}")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict]] = []
        self.title = ""
        self._in_title = False
        self.h1 = 0
        self.text: list[str] = []
        self.ids: list[str] = []
        self.jsonld: list[str] = []
        self._in_ld = False
        self._skip = 0
        self.lang = None

    def handle_starttag(self, tag, attrs):
        a = {k: (v if v is not None else "") for k, v in attrs}
        self.tags.append((tag, a))
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self.h1 += 1
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "script":
            if a.get("type") == "application/ld+json":
                self._in_ld = True
            self._skip += 1
        if tag == "style":
            self._skip += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script":
            self._in_ld = False
            self._skip -= 1
        if tag == "style":
            self._skip -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif self._in_ld:
            self.jsonld.append(data)
        elif not self._skip:
            self.text.append(data)

    def meta(self, name):
        for t, a in self.tags:
            if t == "meta" and a.get("name") == name:
                return a.get("content")
        return None

    def links(self, rel):
        return [a for t, a in self.tags if t == "link" and rel in a.get("rel", "").split()]


def parse(p: Path) -> Page:
    pg = Page()
    pg.feed(p.read_text(encoding="utf-8"))
    return pg


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def file_for(path: str) -> Path | None:
    """Map a site path ('/en/how-it-works/') to its file in dist."""
    if not path.startswith("/"):
        return None
    p = DIST / path.lstrip("/")
    if path.endswith("/"):
        p = p / "index.html"
    return p if p.is_file() else None


def rel_url(u: str) -> str:
    """Absolute URL on BASE -> site path."""
    return u[len(BASE):] if u.startswith(BASE) else u


def main() -> int:
    if not DIST.is_dir():
        print("web/dist missing: run python3 web/build.py first")
        return 1
    build.load_languages()
    pages: dict[tuple[str, str], Page] = {}
    for lg in build.LANGS:
        for key in build.PAGES:
            f = DIST / build.path(lg, key).strip("/") / "index.html"
            if not f.is_file():
                err(f"{lg}/{key}", f"file missing: {f.relative_to(DIST)}")
                continue
            pages[(lg, key)] = parse(f)

    titles: dict[tuple[str, str], str] = {}
    descs: dict[tuple[str, str], str] = {}
    for (lg, key), pg in pages.items():
        where = f"{lg}{build.path(lg, key)[3:] or '/'}"
        want_path = build.path(lg, key)
        # lang
        if pg.lang != lg:
            err(where, f'html lang is "{pg.lang}", expected "{lg}"')
        # title / description
        t = norm(pg.title)
        if not TITLE[0] <= len(t) <= TITLE[1]:
            err(where, f"title length {len(t)} not in {TITLE[0]}-{TITLE[1]}: {t!r}")
        d = norm(pg.meta("description") or "")
        if not DESC[0] <= len(d) <= DESC[1]:
            err(where, f"description length {len(d)} not in {DESC[0]}-{DESC[1]}: {d!r}")
        for store, val, what in ((titles, t, "title"), (descs, d, "description")):
            for (lg2, key2), other in store.items():
                if lg2 == lg and other == val:
                    err(where, f"{what} identical to {lg2}/{key2}")
            store[(lg, key)] = val
        # h1
        if pg.h1 != 1:
            err(where, f"{pg.h1} h1 elements, expected exactly 1")
        # canonical
        can = pg.links("canonical")
        if len(can) != 1:
            err(where, f"{len(can)} canonical links, expected 1")
        elif can[0]["href"] != BASE + want_path:
            err(where, f"canonical {can[0]['href']} != {BASE + want_path}")
        # hreflang reciprocity
        alts = {a.get("hreflang"): a["href"] for a in pg.links("alternate") if "hreflang" in a}
        expected = {build.LANG[l2]["hreflang"]: build.url(l2, key) for l2 in build.LANGS}
        expected["x-default"] = build.url(build.LANGS[0], key)
        if alts != expected:
            err(where, f"hreflang set differs: got {sorted(alts)} expected {sorted(expected)}")
        for code, href in alts.items():
            target_lg = next((l2 for l2 in build.LANGS if build.LANG[l2]["hreflang"] == code), build.LANGS[0])
            other = pages.get((target_lg, key))
            if other is None:
                err(where, f"hreflang {code} points to missing page {href}")
                continue
            back = {a.get("hreflang"): a["href"] for a in other.links("alternate") if "hreflang" in a}
            mine = build.LANG[lg]["hreflang"]
            if back.get(mine) != build.url(lg, key):
                err(where, f"hreflang not reciprocal: {href} does not point back with hreflang={mine}")
            if rel_url(href) != build.path(target_lg, key):
                err(where, f"hreflang {code} href {href} is not the page's own URL")
        # skip link, img alt, duplicate ids
        if not any(t2 == "a" and a.get("class") == "skip" and a.get("href") == "#main" for t2, a in pg.tags):
            err(where, "skip link missing")
        for t2, a in pg.tags:
            if t2 == "img" and not a.get("alt"):
                err(where, f"img without alt: {a.get('src')}")
        dup = {i for i in pg.ids if pg.ids.count(i) > 1}
        if dup:
            err(where, f"duplicate ids: {sorted(dup)}")
        if "main" not in pg.ids:
            err(where, 'no element with id="main"')

        # links and external resources
        for tag, a in pg.tags:
            for attr in ("href", "src", "srcset", "data", "action", "poster", "content"):
                if attr not in a:
                    continue
                val = a[attr].strip()
                if attr == "content":
                    if tag == "meta" and a.get("http-equiv", "").lower() == "refresh":
                        err(where, "meta refresh found")
                    if tag == "meta" and a.get("property") in ("og:url",) and not val.startswith(BASE):
                        err(where, f"og:url not on BASE: {val}")
                    continue
                if tag == "link" and attr == "href" and not re.match(r"https?:", val):
                    pass
                if re.match(r"(https?:)?//", val, re.I):
                    ok = False
                    if tag == "a" and attr == "href" and (val.startswith(GITHUB) or val in LEGAL_URLS):
                        ok = True
                    if tag == "link" and a.get("rel") in ("canonical", "alternate") and val.startswith(BASE):
                        ok = True
                    if not ok:
                        err(where, f"external resource/link not allowed: <{tag} {attr}={val}>")
                    continue
                if attr == "srcset":
                    continue
                if val.startswith(("mailto:", "tel:", "javascript:", "data:")):
                    err(where, f"unexpected scheme in <{tag} {attr}={val}>")
                    continue
                if tag == "a" and attr == "href" and val.startswith(GITHUB):
                    continue
                # internal
                sp = urlsplit(val)
                target = sp.path or want_path
                if not target.startswith("/"):
                    err(where, f"relative link not allowed: {val}")
                    continue
                f = file_for(target)
                if f is None:
                    err(where, f"broken internal link: {val}")
                    continue
                if sp.fragment:
                    if f.suffix == ".html":
                        tp = pages.get(next(((l2, k2) for (l2, k2) in pages
                                             if build.path(l2, k2) == target), None)) \
                            if target != want_path else pg
                        ids = tp.ids if tp else parse(f).ids
                        if sp.fragment not in ids:
                            err(where, f"anchor #{sp.fragment} not found in {target}")
        # JSON-LD
        blocks = "".join(pg.jsonld)
        scripts = re.findall(r'<script type="application/ld\+json">(.*?)</script>',
                             (DIST / build.path(lg, key).strip("/") / "index.html").read_text(encoding="utf-8"), re.S)
        types = []
        for s in scripts:
            try:
                data = json.loads(s)
            except json.JSONDecodeError as e:
                err(where, f"JSON-LD does not parse: {e}")
                continue
            types.append(data.get("@type"))
            if "offers" in json.dumps(data):
                err(where, "JSON-LD contains 'offers'")
            if data.get("@type") == "FAQPage":
                visible = norm(" ".join(pg.text))
                for q in data["mainEntity"]:
                    qn = norm(q["name"])
                    if qn not in visible:
                        err(where, f"FAQPage question not in visible text: {qn!r}")
                    an = norm(q["acceptedAnswer"]["text"])
                    if an not in visible:
                        err(where, f"FAQPage answer not in visible text for: {qn!r}")
                if not data["mainEntity"]:
                    err(where, "FAQPage without questions")
        if key == "home" and "SoftwareApplication" not in types:
            err(where, "home page lacks SoftwareApplication JSON-LD")
        if key == "faq" and "FAQPage" not in types:
            err(where, "faq page lacks FAQPage JSON-LD")
        if key not in ("home", "faq") and types:
            err(where, f"unexpected JSON-LD types {types}")
        del blocks

    # root, 404
    root = DIST / "index.html"
    if root.is_file():
        rp = parse(root)
        if not rp.links("canonical"):
            err("/", "root page lacks canonical")
        if rp.h1 != 1:
            err("/", f"root has {rp.h1} h1")
        for tag, a in rp.tags:
            for attr in ("href", "src"):
                v = a.get(attr, "")
                if re.match(r"https?://", v) and not (tag == "link" and v.startswith(BASE)):
                    err("/", f"external reference {v}")
                elif v.startswith("/") and file_for(v) is None:
                    err("/", f"broken link {v}")
    else:
        err("/", "index.html missing")

    # CSS: no external references
    css_dir = DIST / "css"
    for f in css_dir.glob("*.css"):
        c = f.read_text(encoding="utf-8")
        if re.search(r"https?://", c) or "@import" in c:
            err(f"css/{f.name}", "external reference or @import")
        for m in re.finditer(r'url\("?([^")]+)"?\)', c):
            if not file_for(m.group(1)):
                err(f"css/{f.name}", f"url() target missing: {m.group(1)}")
    # any script tag at all
    for f in DIST.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        if re.search(r"<script\b(?![^>]*ld\+json)", s):
            err(str(f.relative_to(DIST)), "script element found (site must be script-free)")

    # sitemap
    sm = DIST / "sitemap.xml"
    try:
        tree = ET.parse(sm)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
        urls = tree.getroot().findall("s:url", ns)
        locs = [u.find("s:loc", ns).text for u in urls]
        want = [build.url(lg, k) for k in build.PAGES for lg in build.LANGS]
        if sorted(locs) != sorted(want):
            err("sitemap.xml", f"URL set differs: missing {sorted(set(want) - set(locs))} "
                               f"extra {sorted(set(locs) - set(want))}")
        for u in urls:
            loc = u.find("s:loc", ns).text
            if file_for(rel_url(loc)) is None:
                err("sitemap.xml", f"{loc} has no file")
            alts = {x.get("hreflang"): x.get("href") for x in u.findall("x:link", ns)}
            if "x-default" not in alts or len(alts) != len(build.LANGS) + 1:
                err("sitemap.xml", f"{loc}: alternates incomplete {sorted(alts)}")
            if loc not in alts.values():
                err("sitemap.xml", f"{loc}: does not list itself among alternates")
    except Exception as e:  # noqa: BLE001
        err("sitemap.xml", f"cannot parse: {e}")
    rb = DIST / "robots.txt"
    if not rb.is_file() or f"Sitemap: {BASE}/sitemap.xml" not in rb.read_text():
        err("robots.txt", "missing or without Sitemap line")

    n = len(pages)
    if errors:
        print(f"check FAILED: {len(errors)} problem(s) in {n} pages\n")
        for e in errors:
            print(" -", e)
        return 1
    print(f"check OK: {n} pages in {len(build.LANGS)} languages "
          f"(title, description, h1, canonical, hreflang, links, anchors, external resources, JSON-LD, FAQ, sitemap)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
