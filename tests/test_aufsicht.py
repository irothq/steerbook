# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 6: Aufsichtsnachweis nach regeln/aufsicht-v0.1 — jede Schwelle genau am Rand."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import UTC, datetime, timedelta

import pytest
from hilfen import WURZEL, grund_record, ob3_schema
from jsonschema import Draft201909Validator, FormatChecker

from steerbook.aufsicht import aufsicht_ausstellen, bewerten
from steerbook.ausstellen import AusstellFehler
from steerbook.beweis import record_signieren
from steerbook.jws import kompakt_pruefen
from steerbook.pruefen import nachweis_pruefen

JETZT = datetime(2026, 11, 6, 12, 0, 0, tzinfo=UTC)
NULL_H = dict.fromkeys(("prompts", "interventions", "interruptions", "rejections", "approvals",
                        "takeovers", "external_edits", "corrections"), 0)


def satz(n=20, tage=5, sek=1800, prompts=5, abgelehnt=10, beginn=datetime(2026, 3, 2, 8, 0),
         zweites_modell=0, aenderung=None) -> list[dict]:
    """n Sitzungen über `tage` Kalendertage; die ersten `abgelehnt` mit je einer Ablehnung."""
    rs = []
    for i in range(n):
        start = beginn + timedelta(days=i % tage, minutes=i)
        h = {**NULL_H, "prompts": prompts, "rejections": 1 if i < abgelehnt else 0}
        felder = {
            "session_ref": f"{i + 1:032x}", "started": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "ended": (start + timedelta(seconds=sek)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "active_seconds": sek, "human": h,
            "models": ["claude-opus-5-5"] + (["claude-fable-5-1"] if i < zweites_modell else []),
        }
        if aenderung:
            felder = aenderung(i, felder)
        rs.append(grund_record(**felder))
    return rs


def _signiert(rs, wallet):
    return [record_signieren(r, wallet) for r in rs]


def _ein(i, feld, wert):
    def f(j, felder):
        if j == i:
            if feld == "sek":
                felder["active_seconds"] -= wert
            else:
                felder["human"] = {**felder["human"], feld: felder["human"][feld] - wert}
        return felder
    return f


def test_genau_stufe_1():
    b = bewerten(satz(), JETZT)
    assert b.stufe == 1, b.fehlt_fuer_naechste
    assert b.messung == {"sitzungen": 20, "tage": 5, "aktive_sekunden": 36000, "auftraege": 100,
                         "eingriffe": 10, "modelle": 1}
    assert b.fehlt_fuer_naechste[0] == "sitzungen 20/100"


@pytest.mark.parametrize("name,rs,fehlt", [
    ("sitzungen", lambda: satz(n=19, sek=1900, prompts=6), "sitzungen 19/20"),
    ("tage", lambda: satz(tage=4), "tage 4/5"),
    ("aktive_zeit", lambda: satz(aenderung=_ein(0, "sek", 1)), "aktive_stunden 10.0/10"),
    ("auftraege", lambda: satz(aenderung=_ein(0, "prompts", 1)), "auftraege 99/100"),
    ("eingriffe", lambda: satz(abgelehnt=9), "eingriffe 9/10"),
    ("quote", lambda: satz(prompts=30, abgelehnt=11), "eingriffsquote 1.8 %/2.0 %"),
])
def test_eine_schwelle_knapp_verfehlt(name, rs, fehlt):
    b = bewerten(rs(), JETZT)
    assert b.stufe == 0 and b.fehlt_fuer_naechste == [fehlt], b.fehlt_fuer_naechste


def test_quote_genau_am_rand():
    assert bewerten(satz(prompts=30, abgelehnt=12), JETZT).stufe == 1  # 12/600 = 2,0 %


def test_nur_abnicken_gibt_keinen_nachweis():
    b = bewerten(satz(n=400, tage=80, sek=3600, prompts=10, abgelehnt=0), JETZT)
    assert b.stufe == 0
    assert "eingriffe 0/10" in b.fehlt_fuer_naechste
    assert "eingriffsquote 0.0 %/2.0 %" in b.fehlt_fuer_naechste


def test_zeitraum_365_tage():
    alt = satz(beginn=datetime(2025, 10, 1, 8, 0))
    assert bewerten(alt, JETZT).stufe == 0
    assert bewerten(alt, datetime(2026, 9, 1, tzinfo=UTC)).stufe == 1


def test_stufe_3_braucht_zwei_modelle():
    gross = dict(n=300, tage=60, sek=2400, prompts=7, abgelehnt=300)
    assert bewerten(satz(**gross), JETZT).stufe == 2
    b = bewerten(satz(**gross, zweites_modell=1), JETZT)
    assert b.stufe == 3 and b.fehlt_fuer_naechste == []


def test_nachweis_ob3_und_pruefbar(wallet):
    rs = _signiert(satz(), wallet)
    nachweis, jwt, b = aufsicht_ausstellen(rs, wallet, JETZT)
    v = Draft201909Validator(ob3_schema(), format_checker=FormatChecker())
    assert [f.message for f in v.iter_errors(nachweis)] == []
    a = nachweis["credentialSubject"]["achievement"]
    assert a["achievementType"] == "ext:Aufsichtsnachweis" and a["name"] == "Aufsicht Stufe 1"
    assert "Keine Prüfung, kein Kurs, keine Zertifizierung" in a["criteria"]["narrative"]
    bericht = nachweis_pruefen(jwt, jetzt=JETZT, records=rs)
    assert bericht.gueltig, bericht.zeilen()
    stufen = [(s, t, x) for s, t, x in bericht.befunde]
    assert ("ok", "Regelwerk", "Aufsicht v0.1") in stufen
    assert bericht.werte["stufe"] == "1" and bericht.werte["eingriffsquote"] == "10.0"
    assert ("ok", "Belege", "20 Sitzungsnachweise signiert und stimmig") in stufen


def test_hochgesetzte_stufe_faellt_beim_nachrechnen_auf(wallet):
    from pruef_faelle import _neu

    rs = _signiert(satz(), wallet)
    _, jwt, _ = aufsicht_ausstellen(rs, wallet, JETZT)
    _, nl = kompakt_pruefen(jwt)
    for e in nl["credentialSubject"]["result"]:
        if e["resultDescription"].endswith("#stufe"):
            e["value"] = "3"
    bericht = nachweis_pruefen(_neu(nl, wallet), jetzt=JETZT, records=rs)
    assert ("fehler", "Belege") in [(s, t) for s, t, _ in bericht.befunde]


def test_ohne_stufe_kein_nachweis(wallet):
    with pytest.raises(AusstellFehler, match="Stufe 1 nicht erreicht: tage 4/5"):
        aufsicht_ausstellen(_signiert(satz(tage=4), wallet), wallet, JETZT)


def test_befehlszeile(tmp_path, wallet):
    from steerbook.wallet import Wallet

    heim = tmp_path / "heim"
    w = Wallet.anlegen(heim)
    (heim / "records").mkdir()
    for r in _signiert(satz(), w):
        (heim / "records" / f"{r['session_ref']}.json").write_text(json.dumps(r))
    umgebung = {"PYTHONPATH": str(WURZEL / "src"), "PATH": "/usr/bin:/bin"}
    r = subprocess.run([sys.executable, "-m", "steerbook.cli", "--heim", str(heim), "aufsicht",
                        "-o", str(tmp_path / "a.jwt"), "--zeitpunkt", "2026-11-06T12:00:00Z"],
                       capture_output=True, text=True, env=umgebung, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Aufsicht Stufe 1" in r.stdout and "sitzungen 20/100" in r.stdout
    assert kompakt_pruefen((tmp_path / "a.jwt").read_text())[1]["iss"] == w.did
