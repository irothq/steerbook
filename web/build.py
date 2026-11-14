#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Builds the static, multilingual site for irot Steerbook into web/dist/.

Pure standard library. Reads (never writes) the repository one level up; every number on the
pages is computed here from the repository, none is typed into the texts.

    python3 web/build.py
"""

from __future__ import annotations

import ast
import html
import json
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DIST = HERE / "dist"
sys.path.insert(0, str(HERE))

# --- the one place that names the host (provisional: domain not decided) -------------------------
BASE = "https://steerbook.irot.com"
GITHUB = "https://github.com/irothq/steerbook"
SITE_NAME = "irot Steerbook"
LASTMOD = date.today().isoformat()

# Existing legal pages of irot.com (read from https://irot.com/<lang>/ on 2026-11-13, all HTTP 200).
LEGAL = {
    "de": {"imprint": "https://irot.com/de/impressum/", "privacy": "https://irot.com/de/datenschutz/"},
    "en": {"imprint": "https://irot.com/en/imprint/", "privacy": "https://irot.com/en/privacy/"},
    "es": {"imprint": "https://irot.com/es/aviso-legal/", "privacy": "https://irot.com/es/privacidad/"},
    "fr": {"imprint": "https://irot.com/fr/mentions-legales/", "privacy": "https://irot.com/fr/confidentialite/"},
}

# The irot logo and the irot Sans font are the brand of irot, not part of the open-source licence:
# they are not in this repository. Point these variables at the brand kit and the font folder to
# build the site with them; without them the site builds with the system font and a text mark.
#   IROT_BRAND_KIT = folder with static/img/logo-text.svg, logo-text-hueso.svg, static/favicon.svg
#   IROT_FONTS     = folder with irotSans-Medium.woff2, irotSans-Bold.woff2, irotSans-Medium.ttf
KIT = Path(os.environ["IROT_BRAND_KIT"]) if os.environ.get("IROT_BRAND_KIT") else None
FONTS = Path(os.environ["IROT_FONTS"]) if os.environ.get("IROT_FONTS") else None
HAS_LOGO = bool(KIT and (KIT / "static/img/logo-text.svg").is_file()
                and (KIT / "static/img/logo-text-hueso.svg").is_file()
                and (KIT / "static/favicon.svg").is_file())
HAS_FONTS = bool(FONTS and all((FONTS / f).is_file() for f in (
    "irotSans-Medium.woff2", "irotSans-Bold.woff2", "irotSans-Medium.ttf")))
ICON_LINK = '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n' if HAS_LOGO else ""

LANGS = ["en", "de", "es", "fr"]            # first = x-default
PAGES = ["home", "how", "verify", "oversight", "trailer", "faq"]
NAV = ["how", "verify", "oversight", "trailer", "faq"]
LOGO_RATIO = 1483.985 / 806.0


# ============================================================================================
# Facts from the repository
# ============================================================================================
def _read(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def _json(rel: str):
    return json.loads(_read(rel))


def facts() -> dict:
    F: dict = {}
    # test functions: ast over tests/*.py
    n_tests = n_files = 0
    for p in sorted((REPO / "tests").glob("*.py")):
        tree = ast.parse(p.read_text(encoding="utf-8"))
        c = sum(1 for x in ast.walk(tree)
                if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name.startswith("test_"))
        n_tests += c
        n_files += 1 if c else 0
    F["n_tests"], F["n_test_files"] = n_tests, n_files
    # corpus
    F["n_cases"] = len(list((REPO / "korpus/steerbook-cc/faelle").glob("*.yaml")))
    # metrics
    kz = _json("src/steerbook/regeln/kennzahlen-v0.1.json")
    F["metrics"] = [m["id"] for m in kz["kennzahlen"]]
    F["metric_kinds"] = {m["id"]: m["art"] for m in kz["kennzahlen"]}
    F["n_metrics"] = len(F["metrics"])
    # cli commands (names only; texts are written per language)
    cli = _read("src/steerbook/cli.py")
    F["commands"] = re.findall(r'sub\.add_parser\("([a-z-]+)"', cli)
    F["n_cmds"] = len(F["commands"])
    # version, licence
    pp = _read("pyproject.toml")
    F["version"] = re.search(r'^version = "([^"]+)"', pp, re.M).group(1)
    F["python"] = re.search(r'requires-python = ">=([0-9.]+)"', pp).group(1)
    F["licence"] = re.search(r'^license = "([^"]+)"', pp, re.M).group(1)
    spec = _read("docs/SPEC.md")
    m = re.search(r"specification (v[0-9.]+) \(draft, ([^)]+)\)", spec)
    F["spec_version"], F["spec_date"] = m.group(1), m.group(2)
    F["spec_lines"] = len(spec.splitlines())
    # supervision rules
    y = _read("src/steerbook/regeln/aufsicht-v0.1.yaml")
    F["valid_days"] = int(re.search(r"^gueltig_tage: (\d+)", y, re.M).group(1))
    F["window_days"] = int(re.search(r"^zeitraum_tage: (\d+)", y, re.M).group(1))
    levels = {}
    for m in re.finditer(r"- stufe: (\d+)\s+name: .+?\s+mindestens: \{(.*?)\}", y, re.S):
        levels[int(m.group(1))] = {k: int(v) for k, v in re.findall(r"(\w+):\s*(\d+)", m.group(2))}
    F["levels"] = levels
    # record limits
    F["max_chars"] = int(re.search(r"^MAX_ZEICHEN\s*=\s*([0-9_]+)", _read("src/steerbook/pruefen.py"), re.M)
                         .group(1).replace("_", ""))
    # examples
    recs = []
    for p in sorted((REPO / "beispiele/records").glob("*.json")):
        recs.append(json.loads(p.read_text(encoding="utf-8")))
    F["example_records"] = recs
    F["schema_id"] = recs[0]["schema"]
    cred = _json("beispiele/steerbook.json")
    F["cred"] = cred
    F["cred_results"] = {r["resultDescription"].split("#")[1]: r["value"]
                         for r in cred["credentialSubject"]["result"]}
    sup = _json("beispiele/aufsicht.json")
    F["sup"] = sup
    F["sup_results"] = {r["resultDescription"].split("#")[1]: r["value"]
                        for r in sup["credentialSubject"]["result"]}
    F["sup_sessions"] = len(list((REPO / "beispiele/aufsicht-records").glob("*.json")))
    F["trailer_txt"] = _read("beispiele/trailer.txt").strip()
    cr = F["cred_results"]
    F["ex_sessions"], F["ex_prompts"] = cr["sitzungen"], cr["auftraege"]
    F["ex_interruptions"], F["ex_rejections"] = cr["unterbrechungen"], cr["ablehnungen"]
    F["ex_corrections"], F["ex_tool_calls"] = cr["korrekturen"], cr["werkzeugaufrufe"]
    assert set(F["cred_results"]) == set(F["metrics"]), "example credential does not match metrics"
    assert len(F["cred_results"]) == F["n_metrics"]
    return F


# ============================================================================================
# Components (generated blocks, labels per language)
# ============================================================================================
def esc(s) -> str:
    return html.escape(str(s), quote=True)


def c_facts(L, F):
    u = L["ui"]["facts"]
    items = [(F["n_metrics"], u["metrics"]), (F["n_cases"], u["cases"]), (F["n_tests"], u["tests"]),
             (F["n_cmds"], u["commands"]), (3, u["levels"])]
    lis = "".join(f"<li><strong>{n}</strong><span>{esc(t)}</span></li>" for n, t in items)
    return f'<ul class="facts">{lis}</ul>'


def c_rec_table(L, F):
    u = L["ui"]["rec"]
    cols = ["prompts", "interruptions", "rejections", "corrections", "tool_calls", "tests"]
    head = "".join(f'<th scope="col" class="num">{esc(u[c])}</th>' for c in cols)
    rows = []
    for r in F["example_records"]:
        h, a, o = r["human"], r["agent"], r["outcome"]
        vals = [h["prompts"], h["interruptions"], h["rejections"], h["corrections"], a["tool_calls"],
                f'{o["test_runs_ok"]} / {o["test_runs"]}']
        rid = r["id"].rsplit(":", 1)[1][:8]
        cells = "".join(f'<td class="num">{esc(v)}</td>' for v in vals)
        rows.append(f'<tr><th scope="row"><code>{rid}…</code></th>{cells}</tr>')
    return ('<div class="tablewrap"><table>'
            f'<caption>{esc(u["caption"])}</caption>'
            f'<thead><tr><th scope="col">{esc(u["record"])}</th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def _kv_table(caption, names, ids, values, head=("", ""), unit=None):
    rows = []
    for i in ids:
        v = values[i]
        rows.append(f'<tr><th scope="row">{esc(names[i])}</th><td class="num">{esc(v)}</td></tr>')
    return ('<div class="tablewrap narrow"><table class="kv">'
            f'<caption>{esc(caption)}</caption>'
            f'<thead><tr><th scope="col">{esc(head[0])}</th><th scope="col" class="num">{esc(head[1])}</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def c_cred_table(L, F):
    names = L["metrics"]
    miss = [i for i in F["metrics"] if i not in names]
    assert not miss, f"{L['code']}: metric names missing for {miss}"
    u = L["ui"]["cred"]
    ids = F["metrics"]
    pct = {i for i, k in F["metric_kinds"].items() if k == "Percent"}
    vals = {i: (F["cred_results"][i] + (" %" if i in pct else "")) for i in ids}
    return _kv_table(u["caption"], names, ids, vals, head=(u["metric"], u["value"]))


def c_sup_table(L, F):
    names = L["sup_metrics"]
    u = L["ui"]["supcred"]
    order = ["stufe", "sitzungen", "tage", "aktive_stunden", "auftraege", "eingriffe", "eingriffsquote", "modelle"]
    assert set(order) == set(F["sup_results"]), "supervision example result ids changed"
    vals = dict(F["sup_results"])
    vals["eingriffsquote"] += " %"
    return _kv_table(u["caption"].replace("{n}", str(F["sup_sessions"])), names, order, vals,
                     head=(u["metric"], u["value"]))


def c_levels_table(L, F):
    names = L["sup_metrics"]
    u = L["ui"]["levels"]
    rows_def = [("sitzungen", 1), ("tage", 1), ("aktive_stunden", 1), ("auftraege", 1), ("eingriffe", 1),
                ("eingriffsquote_promille", 0.1), ("modelle", 1)]
    lv = F["levels"]
    assert sorted(lv) == [1, 2, 3]
    head = "".join(f'<th scope="col" class="num">{esc(u["level"])} {n}</th>' for n in sorted(lv))
    body = []
    for key, _div in rows_def:
        name = names["eingriffsquote"] if key == "eingriffsquote_promille" else names[key]
        cells = []
        for n in sorted(lv):
            v = lv[n][key]
            cells.append(f"{v / 10:.1f} %" if key == "eingriffsquote_promille" else str(v))
        body.append(f'<tr><th scope="row">{esc(name)}</th>'
                    + "".join(f'<td class="num">{esc(c)}</td>' for c in cells) + "</tr>")
    return ('<div class="tablewrap"><table>'
            f'<caption>{esc(u["caption"])}</caption>'
            f'<thead><tr><th scope="col">{esc(u["measure"])}</th>{head}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')


def c_trailer(L, F):
    return f'<pre class="code" tabindex="0"><code>{esc(F["trailer_txt"])}</code></pre>'


def c_commands(L, F):
    u = L["ui"]["cmds"]
    texts = L["commands"]
    miss = [c for c in F["commands"] if c not in texts]
    assert not miss, f"{L['code']}: command texts missing for {miss}"
    rows = "".join(f'<tr><th scope="row"><code>steerbook {esc(c)}</code></th><td>{esc(texts[c])}</td></tr>'
                   for c in F["commands"])
    return ('<div class="tablewrap"><table>'
            f'<caption>{esc(u["caption"])}</caption>'
            f'<thead><tr><th scope="col">{esc(u["cmd"])}</th><th scope="col">{esc(u["what"])}</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def c_metric_list(L, F):
    return "<ul class=\"cols\">" + "".join(f"<li>{esc(L['metrics'][i])}</li>" for i in F["metrics"]) + "</ul>"


COMPONENTS = {"facts": c_facts, "rec_table": c_rec_table, "cred_table": c_cred_table,
              "sup_table": c_sup_table, "levels_table": c_levels_table, "trailer": c_trailer,
              "commands": c_commands, "metric_list": c_metric_list}


# ============================================================================================
# Rendering
# ============================================================================================
def slug(L, key):
    return "" if key == "home" else L["slugs"][key]


def path(lang, key) -> str:
    s = slug(LANG[lang], key)
    return f"/{lang}/" + (f"{s}/" if s else "")


def url(lang, key) -> str:
    return BASE + path(lang, key)


def fill(L, F, text: str) -> str:
    def values(m):
        k = m.group(1)
        if k.startswith("link:"):
            return path(L["code"], k[5:])
        if k.startswith("gh:"):
            return f"{GITHUB}/blob/main/{k[3:]}"
        if k == "ghroot":
            return GITHUB
        if k == "faq":
            return "".join(f"<h3>{esc(q)}</h3>\n{a}\n" for q, a in L["faq"])
        if k.startswith("c:"):
            return COMPONENTS[k[2:]](L, F)
        if k.startswith("legal:"):
            return LEGAL[L["code"]][k[6:]]
        v = F[k] if k in F else None
        if v is None:
            raise KeyError(f"unknown token [[{k}]] in language {L['code']}")
        return str(v)
    for _ in range(3):                      # components may contain further tokens (FAQ answers)
        text = re.sub(r"\[\[([^\]]+)\]\]", values, text)
        if "[[" not in text:
            break
    return text


def plain(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def head_common(L, key, title, desc, canonical_path):
    code = L["code"]
    alts = []
    for lg in LANGS:
        alts.append(f'<link rel="alternate" hreflang="{LANG[lg]["hreflang"]}" href="{url(lg, key)}">')
    alts.append(f'<link rel="alternate" hreflang="x-default" href="{url(LANGS[0], key)}">')
    og_alt = "".join(f'<meta property="og:locale:alternate" content="{LANG[lg]["locale"]}">'
                     for lg in LANGS if lg != code)
    return (
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{esc(title)}</title>\n"
        f'<meta name="description" content="{esc(desc)}">\n'
        f'<link rel="canonical" href="{BASE}{canonical_path}">\n'
        + "\n".join(alts) + "\n"
        '<meta name="color-scheme" content="light dark">\n'
        + ICON_LINK +
        '<link rel="stylesheet" href="/css/site.css">\n'
        f'<meta property="og:site_name" content="{SITE_NAME}">\n'
        '<meta property="og:type" content="website">\n'
        f'<meta property="og:title" content="{esc(title)}">\n'
        f'<meta property="og:description" content="{esc(desc)}">\n'
        f'<meta property="og:url" content="{BASE}{canonical_path}">\n'
        f'<meta property="og:locale" content="{L["locale"]}">\n{og_alt}\n'
        '<meta name="twitter:card" content="summary">\n'
    )


def jsonld_software(L, F, desc):
    d = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": SITE_NAME,
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": f"Any, with Python {F['python']} or newer",
        "softwareVersion": F["version"],
        "description": desc,
        "url": url(L["code"], "home"),
        "inLanguage": L["code"],
        "license": "https://www.apache.org/licenses/LICENSE-2.0",
        "softwareHelp": url(L["code"], "how"),
        "downloadUrl": GITHUB,
        "sameAs": [GITHUB],
        "creator": {"@type": "Organization", "name": "irot"},
        "featureList": L["feature_list"],
    }
    return d


def jsonld_faq(L, F):
    ents = []
    for q, a in L["faq"]:
        ents.append({"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": plain(fill(L, F, a))}})
    return {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": L["code"], "mainEntity": ents}


def fr_typo(s: str) -> str:
    """French typography: no-break space before : ; ? ! » and after «, outside tags, code and pre."""
    nb = "\u00a0"

    def fix(t):
        t = re.sub(r" ([:;?!»])", nb + r"\1", t)
        return re.sub(r"(«) ", r"\1" + nb, t)
    parts = re.split(r"(<pre\b.*?</pre>|<code\b.*?</code>|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)", s, flags=re.S)
    return "".join(p if i % 2 else fix(p) for i, p in enumerate(parts))


def page_html(L, F, key) -> str:
    code = L["code"]
    P = L["pages"][key]
    u = L["ui"]
    cp = path(code, key)
    parts = [f'<!doctype html>\n<html lang="{code}">\n<head>\n']
    parts.append(head_common(L, key, P["title"], P["desc"], cp))
    ld = []
    if key == "home":
        ld.append(jsonld_software(L, F, P["desc"]))
    if key == "faq":
        ld.append(jsonld_faq(L, F))
    for d in ld:
        parts.append('<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>\n")
    parts.append("</head>\n<body>\n")
    parts.append(f'<a class="skip" href="#main">{esc(u["skip"])}</a>\n')
    # header
    h = 28
    w = round(h * LOGO_RATIO)
    nav = "".join(
        f'<li><a href="{path(code, k)}"' + (' aria-current="page"' if k == key else "") + f'>{esc(L["nav"][k])}</a></li>'
        for k in NAV)
    langs = "".join(
        (f'<li><a href="{path(lg, key)}" hreflang="{LANG[lg]["hreflang"]}" lang="{LANG[lg]["hreflang"]}"'
         + (' aria-current="true"' if lg == code else "") + f'>{esc(LANG[lg]["short"])}</a></li>')
        for lg in LANGS)
    parts.append(
        '<header class="top"><div class="wrap bar">'
        f'<a class="brand" href="{path(code, "home")}">'
        + ('<picture><source media="(prefers-color-scheme: dark)" srcset="/img/logo-text-hueso.svg">'
           f'<img src="/img/logo-text.svg" alt="irot" width="{w}" height="{h}"></picture>'
           if HAS_LOGO else '<span class="brandname">irot</span>')
        + '<span class="brandname">Steerbook</span></a>'
        f'<nav class="main" aria-label="{esc(u["nav_label"])}"><ul>{nav}</ul></nav>'
        f'<nav class="langs" aria-label="{esc(u["lang_label"])}"><ul>{langs}</ul></nav>'
        "</div></header>\n")
    body = fill(L, F, P["body"])
    lead = fill(L, F, P["lead"])
    cls = "page home" if key == "home" else "page"
    parts.append(
        f'<main id="main" class="wrap {cls}"><article>\n'
        f'<p class="kicker">{esc(P["kicker"])}</p>\n<h1>{esc(P["h1"])}</h1>\n'
        f'<p class="lead">{lead}</p>\n{body}\n</article></main>\n')
    # footer
    foot_nav = "".join(f'<li><a href="{path(code, k)}">{esc(L["nav"][k])}</a></li>' for k in ["home"] + NAV)
    parts.append(
        '<footer class="foot"><div class="wrap">'
        f'<nav aria-label="{esc(u["footer_label"])}"><ul class="footnav">{foot_nav}</ul></nav>'
        f'<p class="notcert">{esc(u["not_cert"])}</p>'
        f'<ul class="footnav"><li><a href="{GITHUB}">{esc(u["code"])}</a></li>'
        f'<li><a href="{LEGAL[code]["imprint"]}">{esc(u["imprint"])}</a></li>'
        f'<li><a href="{LEGAL[code]["privacy"]}">{esc(u["privacy"])}</a></li></ul>'
        f'<p class="small">{esc(u["licence"])}</p>'
        f'<p class="small">{esc(u["product"])} · © 2026 irot</p>'
        "</div></footer>\n</body>\n</html>\n")
    doc = "".join(parts)
    return fr_typo(doc) if code == "fr" else doc


# ============================================================================================
# CSS (one small file)
# ============================================================================================
CSS = """/* irot Steerbook: one small stylesheet, no external resources. Palette from the irot brand kit. */
@font-face{font-family:"irot Sans";src:url("/fonts/irotSans-Medium.woff2") format("woff2");font-weight:500;font-style:normal;font-display:swap}
@font-face{font-family:"irot Sans";src:url("/fonts/irotSans-Bold.woff2") format("woff2");font-weight:700;font-style:normal;font-display:swap}
:root{--bg:#F0EBE1;--surface:#F8F5EE;--ink:#2A2621;--muted:#5E574D;--line:#D9D1C1;--link:#8A5E2C;--accent:#A8763C;--btn:#8A5E2C;--btn-ink:#F0EBE1;--slate:#1E3A34;--warn-bg:#F3E6CF;--code-bg:#E7E0D2;
--font:"irot Sans",system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace}
@media (prefers-color-scheme:dark){:root{--bg:#111010;--surface:#1B1917;--ink:#F0EBE1;--muted:#A9A196;--line:#3A3631;--link:#D9A765;--accent:#D9A765;--btn:#D9A765;--btn-ink:#111010;--warn-bg:#2A2217;--code-bg:#1B1917}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:500 1.0625rem/1.65 var(--font)}
.wrap{max-width:62rem;margin:0 auto;padding:0 1rem}
.skip{position:absolute;left:-999px;top:0;background:var(--btn);color:var(--btn-ink);padding:.6rem 1rem;z-index:10}
.skip:focus{left:0}
a{color:var(--link);text-underline-offset:.15em}
a:focus-visible,summary:focus-visible,pre:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.top{border-bottom:1px solid var(--line);background:var(--bg)}
.bar{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;padding-top:.8rem;padding-bottom:.8rem}
.brand{display:inline-flex;align-items:center;gap:.55rem;text-decoration:none;color:var(--ink);font-weight:700}
.brand img{display:block;height:28px;width:auto}
.brandname{font-size:1.15rem;letter-spacing:.01em}
nav ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.1rem .9rem}
nav.main{flex:1 1 auto}
nav a{color:var(--ink);text-decoration:none;padding:.25rem 0;border-bottom:2px solid transparent;font-size:.95rem}
nav a:hover{border-bottom-color:var(--accent)}
nav a[aria-current]{border-bottom-color:var(--accent);font-weight:700}
nav.langs ul{gap:.1rem .6rem}
nav.langs a{font-size:.85rem;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
nav.langs a[aria-current]{color:var(--ink)}
main{padding-top:2rem;padding-bottom:3rem}
article{max-width:46rem}
.home article{max-width:52rem}
.kicker{margin:0 0 .4rem;color:var(--link);font-size:.85rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em}
h1{font-size:clamp(1.9rem,6vw,2.7rem);line-height:1.15;margin:0 0 1rem;font-weight:700;letter-spacing:-.01em}
h2{font-size:1.5rem;line-height:1.25;margin:2.6rem 0 .6rem;font-weight:700}
h3{font-size:1.15rem;line-height:1.35;margin:1.6rem 0 .3rem;font-weight:700}
p,ul,ol,dl,table,pre{margin:0 0 1rem}
.lead{font-size:1.2rem;color:var(--ink);max-width:42rem}
ul,ol{padding-left:1.3rem}
li{margin:.25rem 0}
code{font-family:var(--mono);font-size:.9em;background:var(--code-bg);padding:.08em .35em;border-radius:4px;overflow-wrap:anywhere}
pre{font-family:var(--mono);font-size:.85rem;line-height:1.55;background:var(--code-bg);border:1px solid var(--line);border-radius:8px;padding:.9rem 1rem;overflow-x:auto;white-space:pre-wrap;overflow-wrap:anywhere}
pre code{background:none;padding:0;font-size:inherit}
.cta{display:flex;flex-wrap:wrap;gap:.6rem;margin:1.4rem 0 .4rem}
.btn{display:inline-block;background:var(--btn);color:var(--btn-ink);padding:.65rem 1.1rem;border-radius:8px;text-decoration:none;font-weight:700;border:2px solid var(--btn)}
.btn.alt{background:transparent;color:var(--link);border-color:var(--link)}
.btn:hover{filter:brightness(1.08)}
.facts{list-style:none;padding:0;margin:1.6rem 0 0;display:flex;flex-wrap:wrap;gap:.6rem}
.facts li{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:.6rem .9rem;display:flex;flex-direction:column;min-width:7.2rem}
.facts strong{font-size:1.6rem;line-height:1.1;color:var(--accent)}
.facts span{font-size:.85rem;color:var(--muted)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.9rem;margin:1rem 0}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:1rem 1.1rem}
.card h3{margin-top:0}
.card .n{display:inline-block;font-weight:700;color:var(--accent);font-size:1.4rem;line-height:1}
.card p:last-child{margin-bottom:0}
.note{background:var(--warn-bg);border-left:4px solid var(--accent);border-radius:6px;padding:.9rem 1.1rem;margin:1.4rem 0}
.note h2,.note h3{margin-top:0;font-size:1.15rem}
.note ul{margin-bottom:0}
.tablewrap{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:0 0 1rem;border:1px solid var(--line);border-radius:8px;background:var(--surface)}
table{border-collapse:collapse;width:100%;font-size:.92rem;margin:0}
caption{text-align:left;padding:.6rem .8rem;color:var(--muted);font-size:.85rem}
th,td{padding:.45rem .8rem;border-top:1px solid var(--line);text-align:left;vertical-align:top}
thead th{font-size:.8rem;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
tbody th{font-weight:500}
.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.narrow{max-width:34rem}
.cols{columns:2 14rem;column-gap:2rem}
.small{font-size:.85rem;color:var(--muted)}
.faq h3{margin-top:1.8rem}
.steps{counter-reset:s;list-style:none;padding:0}
.steps>li{counter-increment:s;position:relative;padding-left:2.6rem;margin:1rem 0}
.steps>li::before{content:counter(s);position:absolute;left:0;top:.05rem;width:1.9rem;height:1.9rem;border-radius:50%;background:var(--btn);color:var(--btn-ink);font-weight:700;display:grid;place-items:center;font-size:.95rem}
.foot{border-top:1px solid var(--line);background:var(--surface);padding:1.6rem 0 2.4rem;font-size:.92rem}
.footnav{list-style:none;padding:0;margin:0 0 .9rem;display:flex;flex-wrap:wrap;gap:.2rem 1.1rem}
.foot a{color:var(--link)}
.notcert{margin:0 0 .9rem;font-weight:700}
.foot .small{margin:0 0 .3rem}
.choice{max-width:34rem;margin:3rem auto;padding:0 1rem}
.choice ul{list-style:none;padding:0}
.choice li{margin:.5rem 0}
.choice a{display:block;padding:.8rem 1rem;border:1px solid var(--line);border-radius:10px;background:var(--surface);text-decoration:none;font-weight:700}
@media (max-width:40rem){body{font-size:1rem}table{font-size:.85rem}th,td{padding:.4rem .45rem}thead th{font-size:.72rem;letter-spacing:0}.bar{padding-top:.6rem;padding-bottom:.6rem}.brand{order:1}nav.langs{order:2;margin-left:auto}nav.main{order:3;flex-basis:100%}h2{font-size:1.3rem}.lead{font-size:1.1rem}.facts li{min-width:6.2rem}}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
"""


# ============================================================================================
# Site assembly
# ============================================================================================
LANG: dict = {}


def load_languages():
    import importlib
    for lg in LANGS:
        mod = importlib.import_module(f"texte.{lg}")
        LANG[lg] = mod.L
        assert mod.L["code"] == lg


def font_coverage(L, rendered: str, cmap: set[int]) -> list[str]:
    """Characters in running text that irot Sans cannot draw (code blocks are monospace)."""
    t = re.sub(r"<(pre|code|script|style)\b.*?</\1>", " ", rendered, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return sorted({c for c in t if ord(c) > 32 and ord(c) not in cmap})


def read_cmap(path: Path) -> set[int]:
    import struct
    d = path.read_bytes()
    n = struct.unpack(">H", d[4:6])[0]
    off = 0
    for i in range(n):
        tag, _, o, _ = struct.unpack(">4sIII", d[12 + 16 * i:28 + 16 * i])
        if tag == b"cmap":
            off = o
    nt = struct.unpack(">H", d[off + 2:off + 4])[0]
    cps: set[int] = set()
    for i in range(nt):
        _, _, so = struct.unpack(">HHI", d[off + 4 + 8 * i:off + 12 + 8 * i])
        s = off + so
        fmt = struct.unpack(">H", d[s:s + 2])[0]
        if fmt == 4:
            sc = struct.unpack(">H", d[s + 6:s + 8])[0] // 2
            ends = struct.unpack(f">{sc}H", d[s + 14:s + 14 + 2 * sc])
            starts = struct.unpack(f">{sc}H", d[s + 16 + 2 * sc:s + 16 + 4 * sc])
            for a, b in zip(starts, ends, strict=False):
                cps.update(range(a, b + 1))
        elif fmt == 12:
            ng = struct.unpack(">I", d[s + 12:s + 16])[0]
            for g in range(ng):
                a, b, _ = struct.unpack(">III", d[s + 16 + 12 * g:s + 28 + 12 * g])
                cps.update(range(a, b + 1))
    return cps


def write(rel: str, text: str):
    p = DIST / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def sitemap() -> str:
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for key in PAGES:
        for lg in LANGS:
            out.append("<url>")
            out.append(f"<loc>{url(lg, key)}</loc>")
            out.append(f"<lastmod>{LASTMOD}</lastmod>")
            for lg2 in LANGS:
                out.append(f'<xhtml:link rel="alternate" hreflang="{LANG[lg2]["hreflang"]}" href="{url(lg2, key)}"/>')
            out.append(f'<xhtml:link rel="alternate" hreflang="x-default" href="{url(LANGS[0], key)}"/>')
            out.append("</url>")
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def root_page() -> str:
    items = "".join(
        f'<li><a href="{path(lg, "home")}" hreflang="{LANG[lg]["hreflang"]}" lang="{LANG[lg]["hreflang"]}">'
        f'{esc(LANG[lg]["name"])}</a></li>' for lg in LANGS)
    alts = "".join(f'<link rel="alternate" hreflang="{LANG[lg]["hreflang"]}" href="{url(lg, "home")}">\n' for lg in LANGS)
    desc = LANG["en"]["root_desc"]
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{SITE_NAME}</title>\n"
        f'<meta name="description" content="{esc(desc)}">\n'
        f'<link rel="canonical" href="{url("en", "home")}">\n{alts}'
        f'<link rel="alternate" hreflang="x-default" href="{url("en", "home")}">\n'
        '<meta name="robots" content="noindex, follow">\n'
        '<meta name="color-scheme" content="light dark">\n'
        + ICON_LINK +
        '<link rel="stylesheet" href="/css/site.css">\n</head>\n<body>\n'
        '<main id="main" class="choice"><h1>irot Steerbook</h1>\n'
        f'<p>{esc(desc)}</p>\n<ul>{items}</ul>\n'
        f'<p class="small">{esc(LANG["en"]["ui"]["not_cert"])}</p></main>\n</body>\n</html>\n')


def not_found() -> str:
    L = LANG["en"]
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>Page not found · {SITE_NAME}</title>\n"
        '<meta name="robots" content="noindex">\n<meta name="color-scheme" content="light dark">\n'
        '<link rel="stylesheet" href="/css/site.css">\n</head>\n<body>\n'
        '<main id="main" class="choice"><h1>Page not found</h1>\n'
        f'<p><a href="{path("en", "home")}">{esc(L["pages"]["home"]["h1"])}</a></p></main>\n</body>\n</html>\n')


def main() -> int:
    load_languages()
    F = facts()
    DIST.mkdir(parents=True, exist_ok=True)
    for child in DIST.iterdir():              # empty the folder but keep it (a running http.server stays valid)
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    # brand assets (read only), only if the variables point at them; see the top of this file
    assets = []
    if HAS_LOGO:
        assets += [(KIT / "static/img/logo-text.svg", "img/logo-text.svg"),
                   (KIT / "static/img/logo-text-hueso.svg", "img/logo-text-hueso.svg"),
                   (KIT / "static/favicon.svg", "favicon.svg")]
    if HAS_FONTS:
        assets += [(FONTS / "irotSans-Medium.woff2", "fonts/irotSans-Medium.woff2"),
                   (FONTS / "irotSans-Bold.woff2", "fonts/irotSans-Bold.woff2")]
    for src, dst in assets:
        (DIST / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, DIST / dst)
    print("brand assets:", "logo" if HAS_LOGO else "no logo (text mark)", "|",
          "irot Sans" if HAS_FONTS else "no irot Sans (system font)")
    css = CSS if HAS_FONTS else "\n".join(
        line for line in CSS.splitlines() if not line.startswith("@font-face"))
    write("css/site.css", css)
    cmap = read_cmap(FONTS / "irotSans-Medium.ttf") if HAS_FONTS else None
    problems = 0
    for lg in LANGS:
        L = LANG[lg]
        for key in PAGES:
            doc = page_html(L, F, key)
            write(path(lg, key).strip("/") + "/index.html", doc)
            body = doc.split("<body>", 1)[1]
            bad = font_coverage(L, body, cmap) if cmap else []
            if bad:
                problems += 1
                print(f"warning: {lg}/{key}: characters not in irot Sans: {''.join(bad)}")
    write("index.html", root_page())
    write("404.html", not_found())
    write("sitemap.xml", sitemap())
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    n = len(PAGES) * len(LANGS)
    print(f"built {n} pages ({len(LANGS)} languages x {len(PAGES)}) + root, 404, sitemap, robots -> {DIST}")
    print(f"facts: tests={F['n_tests']} in {F['n_test_files']} files, cases={F['n_cases']}, metrics={F['n_metrics']}, "
          f"commands={F['n_cmds']}, version={F['version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
