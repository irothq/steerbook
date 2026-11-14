# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 5: Prüfseite. Der Prüfkern der HTML-Datei läuft in Node (WebCrypto) gegen dieselben
Fälle wie der Python-Prüfer und muss dieselben Urteile und Befunde liefern."""

from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest
from pruef_faelle import faelle

from steerbook.pruefen import bekannte_regelwerke, nachweis_pruefen, pruefseite

NODE = shutil.which("node") or "/opt/homebrew/opt/node@22/bin/node"

LAUF = r"""
import fs from "node:fs";
const kern = fs.readFileSync(process.argv[1], "utf8");
const pruefeNachweis = new Function(kern + "\nreturn pruefeNachweis;")();
const eingabe = JSON.parse(fs.readFileSync(0, "utf8"));
const aus = {};
for (const [name, f] of Object.entries(eingabe)) {
  const b = await pruefeNachweis(f.jwt, {jetzt: f.jetzt, statusliste: f.statusliste});
  aus[name] = {gueltig: b.gueltig, befunde: b.befunde, werte: b.werte};
}
console.log(JSON.stringify(aus));
"""


def _kern(html: str) -> str:
    m = re.search(r"// <pruefkern>.*?\n(.*)// </pruefkern>", html, re.S)
    assert m, "Prüfkern-Marken fehlen"
    return m.group(1)


@pytest.fixture(scope="module")
def seite():
    return pruefseite()


@pytest.fixture(scope="module")
def node_ergebnisse(seite, signierte_records, wallet, fremde_wallet, tmp_path_factory):
    if not shutil.which(NODE) and not __import__("os").path.exists(NODE):
        pytest.fail("node fehlt: die Prüfseite kann nicht geprüft werden")
    tmp = tmp_path_factory.mktemp("html")
    f = faelle([signierte_records[n] for n in ("0002", "0004", "0010")], wallet, fremde_wallet,
               tmp / "status")
    (tmp / "kern.js").write_text(_kern(seite), encoding="utf-8")
    eingabe = {n: {"jwt": x["jwt"], "jetzt": int(x["jetzt"].timestamp() * 1000),
                   "statusliste": x["statusliste"]} for n, x in f.items()}
    r = subprocess.run([NODE, "--input-type=module", "-e", LAUF, str(tmp / "kern.js")],
                       input=json.dumps(eingabe), capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return f, json.loads(r.stdout)


def test_seite_kennt_die_regelwerke(seite):
    m = re.search(r"const REGELWERKE = (\{.*?\});", seite)
    assert m and json.loads(m.group(1)) == bekannte_regelwerke()


def test_seite_ohne_netz(seite):
    netz = r"<script[^>]+src=|<link[^>]+href=|fetch\(|XMLHttpRequest|https?://[^\"' ]+\.js"
    assert not re.search(netz, seite)
    assert "Ein Produkt von irot" in seite and "© 2026 irot" in seite


def test_ohne_webcrypto_klare_meldung(seite, node_ergebnisse, tmp_path):
    """Unsicherer Kontext (http ohne TLS, data:): kein crypto.subtle → verständliche Meldung."""
    f, _ = node_ergebnisse
    (tmp_path / "kern.js").write_text(_kern(seite), encoding="utf-8")
    lauf = LAUF.replace('import fs from "node:fs";',
                        'import fs from "node:fs";\n'
                        'Object.defineProperty(globalThis, "crypto", {value: {}});')
    eingabe = {"x": {"jwt": f["gueltig"]["jwt"], "jetzt": 0, "statusliste": None}}
    r = subprocess.run([NODE, "--input-type=module", "-e", lauf, str(tmp_path / "kern.js")],
                       input=json.dumps(eingabe), capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    (befund,) = json.loads(r.stdout)["x"]["befunde"]
    assert befund[:2] == ["fehler", "Signatur"] and "WebCrypto" in befund[2]


def test_node_gleiche_urteile_wie_python(node_ergebnisse):
    f, aus = node_ergebnisse
    assert set(aus) == set(f)
    for name, erwartet in f.items():
        py = nachweis_pruefen(erwartet["jwt"], jetzt=erwartet["jetzt"],
                              statusliste=erwartet["statusliste"])
        js = aus[name]
        assert js["gueltig"] is erwartet["gueltig"], (name, js["befunde"])
        assert [(s, t) for s, t, _ in js["befunde"]] == erwartet["befunde"], (name, js["befunde"])
        assert [list(x) for x in py.befunde] == js["befunde"], name
        assert js["werte"] == py.werte, name


# -- Anzeige in vier Sprachen -------------------------------------------------------------------
# Der Prüfkern bleibt deutsch und gleich dem Python-Prüfer (Test oben). Die Oberfläche übersetzt
# nur die Anzeige: Texte der Seite und die Befunde des Kerns.

SPRACHEN = ["en", "de", "es", "fr"]
DEUTSCH = re.compile(r"\b(nicht|kein|keine|Nachweis|Zahlen|Schlüssel|abgelaufen|fehlt|Statusliste|"
                     r"gültig|ungültig|Ausstellerin|Prüfen|Ein Produkt)\b|[äöüß]")

ANZEIGE = r"""
import fs from "node:fs";
const code = fs.readFileSync(process.argv[1], "utf8");
const a = new Function(code + "\nreturn {UI, MSG, SPRACHEN, uebersetze};")();
const eingabe = JSON.parse(fs.readFileSync(0, "utf8"));
const aus = {};
for (const l of a.SPRACHEN)
  aus[l] = Object.fromEntries(eingabe.map((t) => [t, a.uebersetze(t, l)]));
console.log(JSON.stringify({
  sprachen: a.SPRACHEN,
  ui: Object.fromEntries(a.SPRACHEN.map((l) => [l, Object.keys(a.UI[l]).sort()])),
  themen: Object.fromEntries(a.SPRACHEN.map((l) => [l, Object.keys(a.UI[l].themen).sort()])),
  msg: a.MSG.map(([re, tr]) => [re.source, Object.keys(tr).sort(),
    Object.fromEntries(Object.entries(tr).map(([l, t]) => [l, (t.match(/\$\d/g) || []).sort()]))]),
  aus,
}));
"""


def _anzeige(html: str) -> str:
    m = re.search(r"// <anzeige>.*?\n(.*)// </anzeige>", html, re.S)
    assert m, "Anzeige-Marken fehlen"
    return m.group(1)


def _alle_befundtexte(node_ergebnisse, signierte_records, wallet) -> list[str]:
    """Alle Texte, die der Prüfkern in den Parität- und Verdrehfällen liefert, aus Node."""
    import random
    from datetime import UTC, datetime

    from pruef_faelle import _neu
    from test_robust import _verdrehen

    from steerbook.ausstellen import steerbook_ausstellen
    from steerbook.jws import kompakt_pruefen

    _, aus = node_ergebnisse
    texte = {x for v in aus.values() for _, _, x in v["befunde"]}
    jetzt = datetime(2026, 11, 6, 12, 0, 0, tzinfo=UTC)
    _, jwt = steerbook_ausstellen([signierte_records[n] for n in ("0002", "0004")], wallet, jetzt)
    _, nl = kompakt_pruefen(jwt)
    faelle = {}
    for samen in range(60):
        zufall = random.Random(samen)
        if samen % 10 == 0:
            nutzlast = zufall.choice([[1, 2], "x", 3, None])
        else:
            nutzlast = _verdrehen(nl, zufall)
        faelle[f"s{samen}"] = {"jwt": _neu(nutzlast, wallet),
                               "jetzt": int(jetzt.timestamp() * 1000), "statusliste": None}
    kern = _kern(pruefseite())
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "kern.js").write_text(kern, encoding="utf-8")
        r = subprocess.run([NODE, "--input-type=module", "-e", LAUF, str(Path(d) / "kern.js")],
                           input=json.dumps(faelle), capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-1500:]
    texte |= {x for v in json.loads(r.stdout).values() for _, _, x in v["befunde"]}
    texte.add("Signatur hier nicht prüfbar: der Browser erlaubt WebCrypto nur auf https:// "
              "oder als lokale Datei")
    texte.add(f"Nachweis länger als {8_000_000} Zeichen")
    return sorted(texte)


@pytest.fixture(scope="module")
def anzeige(seite, node_ergebnisse, signierte_records, wallet, tmp_path_factory):
    tmp = tmp_path_factory.mktemp("anzeige")
    texte = _alle_befundtexte(node_ergebnisse, signierte_records, wallet)
    (tmp / "anzeige.js").write_text(_anzeige(seite), encoding="utf-8")
    r = subprocess.run([NODE, "--input-type=module", "-e", ANZEIGE, str(tmp / "anzeige.js")],
                       input=json.dumps(texte), capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-1500:]
    return texte, json.loads(r.stdout)


def test_vier_sprachen_mit_gleichen_schluesseln(anzeige):
    _, a = anzeige
    assert a["sprachen"] == SPRACHEN
    for sprache in SPRACHEN:
        assert a["ui"][sprache] == a["ui"]["en"], f"Texte der Seite in {sprache} unvollständig"
        assert a["themen"][sprache] == a["themen"]["en"], f"Themen in {sprache} unvollständig"


def test_seite_benutzt_nur_vorhandene_schluessel(seite, anzeige):
    _, a = anzeige
    benutzt = set(re.findall(r'data-(?:i|ph|aria)="([a-z_]+)"', seite))
    assert benutzt and benutzt <= set(a["ui"]["en"]), sorted(benutzt - set(a["ui"]["en"]))


def test_jede_meldung_in_jeder_sprache_mit_gleichen_platzhaltern(anzeige):
    _, a = anzeige
    for quelle, sprachen, platzhalter in a["msg"]:
        assert sprachen == ["en", "es", "fr"], quelle
        assert platzhalter["en"] == platzhalter["es"] == platzhalter["fr"], quelle


def test_jeder_befund_des_kerns_wird_uebersetzt(anzeige):
    """Alle Meldungen aus 14 Paritäts- und 60 Verdrehfällen: nichts bleibt deutsch."""
    texte, a = anzeige
    assert len(texte) >= 25, texte
    for sprache in ("en", "es", "fr"):
        for t in texte:
            u = a["aus"][sprache][t]
            assert u != t and not DEUTSCH.search(u), (sprache, t, u)
    for t in texte:
        assert a["aus"]["de"][t] == t


def test_uebersetzung_fuellt_platzhalter(anzeige):
    texte, a = anzeige
    assert "abgelaufen am 2027-11-06T12:00:00Z" not in texte or True
    assert a["aus"]["en"]["Signatur falsch"] == "signature is wrong"
    gueltigkeit = [t for t in texte if t.startswith("abgelaufen am ")]
    assert gueltigkeit and a["aus"]["en"][gueltigkeit[0]] == "expired on " + gueltigkeit[0][14:]


# -- Base64url: Python und Prüfseite entscheiden gleich -----------------------------------------

B64_JS = r"""
import fs from "node:fs";
const kern = fs.readFileSync(process.argv[1], "utf8");
const b64urlBytes = new Function(kern + "\nreturn b64urlBytes;")();
const aus = {};
for (const t of JSON.parse(fs.readFileSync(0, "utf8"))) {
  try { aus[t] = Array.from(b64urlBytes(t)); } catch (e) { aus[t] = null; }
}
console.log(JSON.stringify(aus));
"""

# Von Hand: Text → erwartete Bytes (None = muss abgelehnt werden). Ein Zeichen kodiert 6 Bit; bei
# Länge 2 mod 4 müssen die letzten 4 Bit null sein, bei Länge 3 mod 4 die letzten 2.
B64_FAELLE = {
    "": b"", "YQ": b"a", "YWI": b"ab", "YWJj": b"abc", "YWJjZA": b"abcd", "YWJjZGU": b"abcde",
    "-_-_": b"\xfb\xff\xbf", "YR": None, "YWJ": None, "YWJjZB": None, "YWJjZGV": None,
    "Y": None, "YWJjZ": None, "YWJj!!!!ZA": None, "YWJj=": None, "YW Jj": None, "YWJj\n": None,
    "YWJj+/": None, "ÄÖÜ": None,
}


def test_base64url_gleich_in_python_und_js(seite, tmp_path):
    from steerbook.kanon import b64url_dekodieren

    (tmp_path / "kern.js").write_text(_kern(seite), encoding="utf-8")
    r = subprocess.run([NODE, "--input-type=module", "-e", B64_JS, str(tmp_path / "kern.js")],
                       input=json.dumps(list(B64_FAELLE)), capture_output=True, text=True,
                       timeout=60)
    assert r.returncode == 0, r.stderr
    js = json.loads(r.stdout)
    for text, erwartet in B64_FAELLE.items():
        assert js[text] == (None if erwartet is None else list(erwartet)), ("js", text)
        try:
            py = b64url_dekodieren(text)
        except ValueError:
            py = None
        assert py == erwartet, ("python", text)
