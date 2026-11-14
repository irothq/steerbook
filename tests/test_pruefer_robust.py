# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 11: Prüfer (Python und Prüfseite) bei verdrehten, aber gültig signierten Nachweisen.

Die Nutzlast eines echten Nachweises wird zufällig verändert und neu signiert, damit die Prüfung
über die Signatur hinaus in die Form- und Inhaltsprüfung kommt. Beide Prüfer dürfen nie
abstürzen und müssen dieselben Befunde liefern.
"""

from __future__ import annotations

import json
import random
import subprocess
from datetime import UTC, datetime

import pytest
from pruef_faelle import _neu
from test_pruefer_html import LAUF, NODE, _kern
from test_robust import FREMD, _verdrehen

from steerbook.ausstellen import steerbook_ausstellen
from steerbook.jws import kompakt_pruefen
from steerbook.pruefen import MAX_ZEICHEN, nachweis_pruefen, pruefseite

JETZT = datetime(2026, 11, 6, 12, 0, 0, tzinfo=UTC)
SAMEN = 60


@pytest.fixture(scope="module")
def verdreht(signierte_records, wallet):
    _, jwt = steerbook_ausstellen([signierte_records[n] for n in ("0002", "0004")], wallet, JETZT)
    _, nl = kompakt_pruefen(jwt)
    faelle = {}
    for samen in range(SAMEN):
        zufall = random.Random(samen)
        if samen % 10 == 0:  # ganze Nutzlast kein Objekt
            nutzlast = zufall.choice([[1, 2], "x", 3, None, True])
        else:
            nutzlast = _verdrehen(nl, zufall)
        faelle[f"s{samen}"] = _neu(nutzlast, wallet)
    return faelle


def test_python_stuerzt_nie_ab(verdreht):
    for name, jwt in verdreht.items():
        b = nachweis_pruefen(jwt, jetzt=JETZT)
        assert isinstance(b.gueltig, bool), name


def test_node_gleich_python_und_ohne_absturz(verdreht, tmp_path):
    (tmp_path / "kern.js").write_text(_kern(pruefseite()), encoding="utf-8")
    eingabe = {n: {"jwt": j, "jetzt": int(JETZT.timestamp() * 1000), "statusliste": None}
               for n, j in verdreht.items()}
    r = subprocess.run([NODE, "--input-type=module", "-e", LAUF, str(tmp_path / "kern.js")],
                       input=json.dumps(eingabe), capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-2000:]
    aus = json.loads(r.stdout)
    for name, jwt in verdreht.items():
        py = nachweis_pruefen(jwt, jetzt=JETZT)
        assert aus[name]["gueltig"] is py.gueltig, (name, aus[name]["befunde"], py.befunde)
        assert [b[:2] for b in aus[name]["befunde"]] == [[s, t] for s, t, _ in py.befunde], name


def test_zu_grosser_nachweis(wallet, tmp_path):
    riesig = "a" * (MAX_ZEICHEN + 1)
    b = nachweis_pruefen(riesig, jetzt=JETZT)
    assert [(s, t) for s, t, _ in b.befunde] == [("fehler", "Größe")]
    (tmp_path / "kern.js").write_text(_kern(pruefseite()), encoding="utf-8")
    eingabe = {"x": {"jwt": riesig, "jetzt": 0, "statusliste": None}}
    r = subprocess.run([NODE, "--input-type=module", "-e", LAUF, str(tmp_path / "kern.js")],
                       input=json.dumps(eingabe), capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-2000:]
    assert [b[:2] for b in json.loads(r.stdout)["x"]["befunde"]] == [["fehler", "Größe"]]


def test_kein_dreissigster_februar(signierte_records, wallet, tmp_path):
    _, jwt = steerbook_ausstellen([signierte_records["0002"]], wallet, JETZT)
    _, nl = kompakt_pruefen(jwt)
    faelle = {}
    for name, feld in (("von", "validFrom"), ("bis", "validUntil"), ("typ", "type")):
        kaputt = dict(nl)
        kaputt[feld] = "VerifiableCredential OpenBadgeCredential" if feld == "type" else (
            "2026-02-30T00:00:00Z")
        faelle[name] = _neu(kaputt, wallet)
    (tmp_path / "kern.js").write_text(_kern(pruefseite()), encoding="utf-8")
    eingabe = {n: {"jwt": j, "jetzt": int(JETZT.timestamp() * 1000), "statusliste": None}
               for n, j in faelle.items()}
    r = subprocess.run([NODE, "--input-type=module", "-e", LAUF, str(tmp_path / "kern.js")],
                       input=json.dumps(eingabe), capture_output=True, text=True, timeout=120)
    aus = json.loads(r.stdout)
    erwartet = {"von": "validFrom nicht lesbar", "bis": "validUntil nicht lesbar",
                "typ": "kein OpenBadgeCredential"}
    for name, text in erwartet.items():
        py = [x for _, _, x in nachweis_pruefen(faelle[name], jetzt=JETZT).befunde]
        assert text in py and text in [x for _, _, x in aus[name]["befunde"]], (name, py)


def test_fremd_liste_bekannt():
    assert None in FREMD and [] in FREMD
