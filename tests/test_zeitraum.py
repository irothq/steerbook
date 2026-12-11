# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 16: Steerbook-Nachweis für einen Zeitraum (`--von`, `--bis`).

Maßgeblich ist der Kalendertag (UTC) des Beginns einer Sitzung; beide Grenzen gelten mit.
"""

from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime

import pytest
from hilfen import grund_record

from steerbook import cli
from steerbook.ausstellen import AusstellFehler, steerbook_ausstellen
from steerbook.beweis import record_signieren
from steerbook.jws import kompakt_pruefen
from steerbook.pruefen import nachweis_pruefen

JETZT = datetime(2026, 6, 1, 12, 0, 0, tzinfo=UTC)
# (Beginn, Ende, Verweis): vier Sitzungen über drei Monate, eine an jeder Grenze
TAGE = [
    ("2026-01-10T09:00:00Z", "2026-01-10T10:00:00Z", "1"),
    ("2026-02-01T00:00:00Z", "2026-02-01T01:00:00Z", "2"),   # erster Tag des Zeitraums
    ("2026-03-20T09:00:00Z", "2026-03-20T10:00:00Z", "3"),
    ("2026-03-31T23:59:59Z", "2026-04-01T00:30:00Z", "4"),   # Beginn am letzten Tag, Ende danach
    ("2026-04-01T00:00:00Z", "2026-04-01T01:00:00Z", "5"),   # erster Tag nach dem Zeitraum
]


@pytest.fixture(scope="module")
def sitzungen(wallet):
    return [record_signieren(grund_record(started=b, ended=e, session_ref=v * 32), wallet)
            for b, e, v in TAGE]


def _werte(jwt: str) -> dict:
    _, nl = kompakt_pruefen(jwt)
    s = nl["credentialSubject"]
    return {r["resultDescription"].rsplit("#", 1)[1]: r["value"] for r in s["result"]}, nl


def test_nur_sitzungen_im_zeitraum_beide_grenzen_gelten(sitzungen, wallet):
    nachweis, jwt = steerbook_ausstellen(sitzungen, wallet, JETZT, von="2026-02-01",
                                         bis="2026-03-31")
    werte, nl = _werte(jwt)
    assert werte["sitzungen"] == "3"
    ids = {e["id"] for e in nachweis["evidence"]}
    assert ids == {sitzungen[i]["id"] for i in (1, 2, 3)}
    assert nl["credentialSubject"]["activityStartDate"] == "2026-02-01T00:00:00Z"
    assert nl["credentialSubject"]["activityEndDate"] == "2026-04-01T00:30:00Z"


def test_nur_von_und_nur_bis(sitzungen, wallet):
    _, jwt = steerbook_ausstellen(sitzungen, wallet, JETZT, von="2026-03-31")
    assert _werte(jwt)[0]["sitzungen"] == "2"       # 31.03. und 01.04.
    _, jwt = steerbook_ausstellen(sitzungen, wallet, JETZT, bis="2026-01-31")
    assert _werte(jwt)[0]["sitzungen"] == "1"


def test_ohne_zeitraum_alle(sitzungen, wallet):
    _, jwt = steerbook_ausstellen(sitzungen, wallet, JETZT)
    assert _werte(jwt)[0]["sitzungen"] == "5"


def test_leerer_zeitraum_ist_ein_fehler_mit_dem_zeitraum_im_text(sitzungen, wallet):
    with pytest.raises(AusstellFehler, match="2026-07-01"):
        steerbook_ausstellen(sitzungen, wallet, JETZT, von="2026-07-01", bis="2026-07-31")


@pytest.mark.parametrize("von, bis", [("2026-02-30", None), ("gestern", None), (None, "2026-13-01"),
                                      ("26-03-01", None), ("2026-3-1", None), (None, "2026-03-1")])
def test_ungueltiges_datum_wird_abgewiesen(sitzungen, wallet, von, bis):
    """Streng JJJJ-MM-TT: auch «2026-3-1» (das strptime annähme) ist keine gültige Angabe."""
    with pytest.raises(AusstellFehler, match="kein gültiges Datum"):
        steerbook_ausstellen(sitzungen, wallet, JETZT, von=von, bis=bis)


def test_verdrehter_zeitraum_nennt_den_grund(sitzungen, wallet):
    with pytest.raises(AusstellFehler, match="--von 2026-03-02 liegt nach --bis 2026-03-01"):
        steerbook_ausstellen(sitzungen, wallet, JETZT, von="2026-03-02", bis="2026-03-01")


def test_der_zeitraumnachweis_besteht_die_pruefung_auch_mit_allen_records(sitzungen, wallet):
    _, jwt = steerbook_ausstellen(sitzungen, wallet, JETZT, von="2026-02-01", bis="2026-03-31")
    b = nachweis_pruefen(jwt, jetzt=JETZT, records=sitzungen)
    assert b.gueltig, b.zeilen()
    assert ("ok", "Belege") in [(s, t) for s, t, _ in b.befunde]


def test_befehlszeile(tmp_path, wallet, sitzungen, capsys):
    heim = tmp_path / "heim"
    (heim / "records").mkdir(parents=True)
    shutil.copy(wallet.ort / "wallet-privat.json", heim)
    for i, r in enumerate(sitzungen):
        (heim / "records" / f"{i}.json").write_text(json.dumps(r), encoding="utf-8")
    ziel = tmp_path / "q1.jwt"
    code = cli.main(["--heim", str(heim), "ausstellen", "-o", str(ziel), "--von", "2026-02-01",
                     "--bis", "2026-03-31", "--zeitpunkt", "2026-06-01T12:00:00Z"])
    out = capsys.readouterr().out
    assert code == 0 and "3 Sitzungen" in out
    assert _werte(ziel.read_text())[0]["sitzungen"] == "3"
    code = cli.main(["--heim", str(heim), "ausstellen", "-o", str(ziel), "--von", "gestern"])
    err = capsys.readouterr().err
    assert code == 2 and err.startswith("FEHLER: ") and "gestern" in err
