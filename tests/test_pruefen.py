# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 5: Prüfer (Python) — Urteile von Hand, Belege, Nachzählen aus Protokollen, Befehlszeile."""

from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys

import pytest
from hilfen import WURZEL
from pruef_faelle import JETZT, faelle

from steerbook.ausstellen import steerbook_ausstellen
from steerbook.beweis import record_signieren
from steerbook.pruefen import nachweis_pruefen
from steerbook.validieren import record_id

KORPUS = WURZEL / "korpus" / "steerbook-cc" / "daten"
NUMMERN = ("0002", "0004", "0010")


@pytest.fixture(scope="module")
def drei(signierte_records):
    return [signierte_records[n] for n in NUMMERN]


@pytest.fixture(scope="module")
def alle_faelle(drei, wallet, fremde_wallet, tmp_path_factory):
    return faelle(drei, wallet, fremde_wallet, tmp_path_factory.mktemp("status"))


@pytest.mark.parametrize("name", [
    "gueltig", "manipuliert", "abgelaufen", "zu_frueh", "fremder_schluessel", "claims_falsch",
    "regelwerk_unbekannt", "belege_zahl_falsch", "kein_openbadge", "status_offen",
    "status_widerrufen", "status_ohne_liste", "status_fremde_liste", "status_kaputte_liste",
])
def test_urteil(alle_faelle, name):
    f = alle_faelle[name]
    b = nachweis_pruefen(f["jwt"], jetzt=f["jetzt"], statusliste=f["statusliste"])
    assert [(s, t) for s, t, _ in b.befunde] == f["befunde"], b.zeilen()
    assert b.gueltig is f["gueltig"]


def test_werte_im_bericht(alle_faelle):
    b = nachweis_pruefen(alle_faelle["gueltig"]["jwt"], jetzt=JETZT)
    assert b.werte["sitzungen"] == "3" and b.werte["korrekturquote"] == "40.0"


def test_belege_und_nachzaehlen(alle_faelle, drei, tmp_path):
    jwt = alle_faelle["gueltig"]["jwt"]
    for r in drei:
        shutil.copy(KORPUS / f"{_nr(r, drei)}.jsonl", tmp_path)
    b = nachweis_pruefen(jwt, jetzt=JETZT, records=drei, protokolle=tmp_path)
    assert ("ok", "Belege") in [(s, t) for s, t, _ in b.befunde]
    assert ("ok", "Reproduzierbar") in [(s, t) for s, t, _ in b.befunde], b.zeilen()
    (tmp_path / "0010.jsonl").unlink()
    b = nachweis_pruefen(jwt, jetzt=JETZT, records=drei, protokolle=tmp_path)
    assert ("warnung", "Reproduzierbar") in [(s, t) for s, t, _ in b.befunde]
    b = nachweis_pruefen(jwt, jetzt=JETZT, records=drei[:2])
    assert ("fehler", "Belege") in [(s, t) for s, t, _ in b.befunde] and not b.gueltig


def _nr(record, drei):
    return NUMMERN[drei.index(record)]


def test_aufgeblasene_zahlen_fallen_beim_nachzaehlen_auf(drei, wallet, tmp_path):
    """Person ändert ihren Nachweis (mehr Korrekturen) und signiert neu: Signatur und Summen
    stimmen, aber das Protokoll zählt anders."""
    falsch = {k: v for k, v in copy.deepcopy(drei[2]).items() if k != "proof"}
    falsch["human"]["prompts"] += 10
    falsch["id"] = record_id(falsch)
    falsch = record_signieren(falsch, wallet)
    records = [drei[0], drei[1], falsch]
    _, jwt = steerbook_ausstellen(records, wallet, JETZT)
    for nr in NUMMERN:
        shutil.copy(KORPUS / f"{nr}.jsonl", tmp_path)
    ohne = nachweis_pruefen(jwt, jetzt=JETZT, records=records)
    assert ohne.gueltig, ohne.zeilen()
    mit = nachweis_pruefen(jwt, jetzt=JETZT, records=records, protokolle=tmp_path)
    assert ("fehler", "Reproduzierbar") in [(s, t) for s, t, _ in mit.befunde]
    assert not mit.gueltig


def test_ergebnis_passt_nicht_zu_belegen(drei, wallet, alle_faelle):
    from pruef_faelle import _neu, _nutzlast

    nl = _nutzlast(alle_faelle["gueltig"]["jwt"])
    for e in nl["credentialSubject"]["result"]:
        if e["resultDescription"].endswith("#korrekturen"):
            e["value"] = "9"
    b = nachweis_pruefen(_neu(nl, wallet), jetzt=JETZT, records=drei)
    assert ("fehler", "Belege") in [(s, t) for s, t, _ in b.befunde]


def test_befehlszeile_pruefen(alle_faelle, tmp_path):
    datei = tmp_path / "n.jwt"
    umgebung = {"PYTHONPATH": str(WURZEL / "src"), "PATH": "/usr/bin:/bin"}
    for name, code in (("gueltig", 0), ("manipuliert", 1)):
        datei.write_text(alle_faelle[name]["jwt"])
        r = subprocess.run([sys.executable, "-m", "steerbook.cli", "pruefen", str(datei),
                            "--zeitpunkt", "2026-11-06T12:00:00Z"],
                           capture_output=True, text=True, env=umgebung, timeout=60)
        assert r.returncode == code, r.stdout + r.stderr
        assert r.stdout.startswith("GÜLTIG" if code == 0 else "UNGÜLTIG")


def test_bericht_als_json_lesbar(alle_faelle):
    b = nachweis_pruefen(alle_faelle["gueltig"]["jwt"], jetzt=JETZT)
    json.dumps({"befunde": b.befunde, "werte": b.werte})
