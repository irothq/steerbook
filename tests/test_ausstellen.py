# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 4: Signatur der Sitzungsnachweise, Steerbook-Nachweis (OB 3.0, VC-JWT RS256), Widerruf."""

from __future__ import annotations

import copy
import gzip
import json
from datetime import UTC, datetime

import pytest
from hilfen import ob3_schema
from jsonschema import Draft201909Validator, FormatChecker

from steerbook.ausstellen import AusstellFehler, entdoppeln, steerbook_ausstellen, zehntel
from steerbook.beweis import record_pruefen, record_signieren
from steerbook.jws import SignaturFehler, kompakt_pruefen
from steerbook.kanon import b64url, b64url_dekodieren
from steerbook.statusliste import (
    EINTRAEGE,
    bit,
    eintrag_vergeben,
    kodieren,
    liste_ausstellen,
    widerrufen,
)
from steerbook.validieren import record_id

JETZT = datetime(2026, 11, 6, 12, 0, 0, tzinfo=UTC)
CLAIMS = {"iss", "jti", "nbf", "exp", "sub"}


def _ob3_fehler(nachweis: dict) -> list[str]:
    v = Draft201909Validator(ob3_schema(), format_checker=FormatChecker())
    return [f"{list(f.absolute_path)}: {f.message[:200]}" for f in v.iter_errors(nachweis)]


# -- Sitzungsnachweis signieren ------------------------------------------------------------------

def test_record_signatur_gueltig(signierte_records, wallet):
    for nr, r in signierte_records.items():
        assert record_pruefen(r, kid=wallet.kid) == [], nr


def test_record_manipuliert_oder_fremd(signierte_records, wallet, fremde_wallet):
    r = copy.deepcopy(signierte_records["0002"])
    r["human"]["rejections"] = 5
    r["id"] = record_id(r)  # auch mit passender ID: Signatur bricht
    assert [b.ort for b in record_pruefen(r)] == ["/proof/jws"]
    fremd = record_signieren(signierte_records["0002"], fremde_wallet)
    assert record_pruefen(fremd) == []
    assert [b.ort for b in record_pruefen(fremd, kid=wallet.kid)] == ["/proof/kid"]
    ohne = {k: v for k, v in signierte_records["0002"].items() if k != "proof"}
    assert [b.ort for b in record_pruefen(ohne)] == ["/proof"]


# -- Steerbook-Nachweis --------------------------------------------------------------------------

@pytest.fixture(scope="module")
def drei(signierte_records):
    return [signierte_records[n] for n in ("0002", "0004", "0010")]


@pytest.fixture(scope="module")
def ausgestellt(drei, wallet):
    return steerbook_ausstellen(drei, wallet, JETZT)


def test_nachweis_im_offiziellen_ob3_schema(ausgestellt):
    nachweis, _ = ausgestellt
    assert _ob3_fehler(nachweis) == []


@pytest.mark.parametrize("kaputt", ["ohne_validFrom", "falscher_typ", "falscher_kontext",
                                    "achievement_ohne_criteria"])
def test_ob3_schema_greift(ausgestellt, kaputt):
    n = copy.deepcopy(ausgestellt[0])
    if kaputt == "ohne_validFrom":
        del n["validFrom"]
    elif kaputt == "falscher_typ":
        n["type"] = ["VerifiableCredential"]
    elif kaputt == "falscher_kontext":
        n["@context"] = ["https://www.w3.org/2018/credentials/v1", n["@context"][1]]
    else:
        del n["credentialSubject"]["achievement"]["criteria"]
    assert _ob3_fehler(n) != []


def test_jwt_kopf_und_claims_nach_ob3(ausgestellt, wallet):
    nachweis, jwt = ausgestellt
    kopf, nutzlast = kompakt_pruefen(jwt)
    assert kopf == {"alg": "RS256", "kid": wallet.kid, "typ": "JWT"}
    assert nutzlast["iss"] == nachweis["issuer"]["id"] == wallet.did
    assert nutzlast["jti"] == nachweis["id"]
    assert nutzlast["sub"] == nachweis["credentialSubject"]["id"]
    assert nutzlast["nbf"] == int(JETZT.timestamp())
    assert nutzlast["exp"] - nutzlast["nbf"] == 365 * 86400
    assert {k: v for k, v in nutzlast.items() if k not in CLAIMS} == nachweis


def test_summen_von_hand(ausgestellt):
    """0002: 2 Aufträge, 1 Korrektur, 1 Ablehnung, 2 Aufrufe, 7 Zeilen à 5 s → 30 s.
    0004: 2 Aufträge, 1 Korrektur, 1 Eingriff, 1 Test, 2 Aufrufe, 8 Zeilen → 35 s.
    0010: 1 Auftrag, 8 Aufrufe, 3 Tests, 2 Commits, 18 Zeilen → 85 s.  Summe aktiv 150 s."""
    nachweis, _ = ausgestellt
    werte = {e["resultDescription"].rsplit("#", 1)[1]: e["value"]
             for e in nachweis["credentialSubject"]["result"]}
    assert werte == {
        "sitzungen": "3", "aktive_stunden": "0.0", "auftraege": "5", "eingriffe": "1",
        "unterbrechungen": "1", "ablehnungen": "1", "korrekturen": "2", "uebernahmen": "0",
        "werkzeugaufrufe": "12", "testlaeufe": "4", "commits": "2", "werkzeuge": "1",
        "modelle": "1", "korrekturquote": "40.0", "ablehnungsquote": "8.3",
        "eingriffe_je_stunde": "24.0",
    }
    ids = {d["id"] for d in nachweis["credentialSubject"]["achievement"]["resultDescription"]}
    assert {e["resultDescription"] for e in nachweis["credentialSubject"]["result"]} == ids


def test_belege_sind_die_records(ausgestellt, drei):
    nachweis, _ = ausgestellt
    assert sorted(b["id"] for b in nachweis["evidence"]) == sorted(r["id"] for r in drei)
    assert nachweis["credentialSubject"]["activityStartDate"] == "2026-11-06T09:00:00Z"


def test_ausstellen_deterministisch(drei, wallet):
    a, ja = steerbook_ausstellen(drei, wallet, JETZT)
    b, jb = steerbook_ausstellen(list(reversed(drei)), wallet, JETZT)
    assert a == b and ja == jb  # RS256 PKCS#1 v1.5 ist deterministisch


def test_aussage_ohne_uebertreibung(ausgestellt):
    nachweis, _ = ausgestellt
    text = json.dumps(nachweis, ensure_ascii=False).lower()
    assert "selbst ausgestellt" in text and "keine zertifizierung" in text
    for wort in ("zertifiziert", "rechtssicher", "garantiert", "certified"):
        assert wort not in text


def test_jwt_manipuliert(ausgestellt):
    _, jwt = ausgestellt
    kopf, rumpf, sig = jwt.split(".")
    nutzlast = json.loads(b64url_dekodieren(rumpf))
    nutzlast["credentialSubject"]["result"][0]["value"] = "999"
    with pytest.raises(SignaturFehler, match="Signatur falsch"):
        kompakt_pruefen(".".join([kopf, b64url(json.dumps(nutzlast).encode()), sig]))
    fremder_kopf = b64url(json.dumps({"alg": "none", "kid": "x"}).encode())
    with pytest.raises(SignaturFehler):
        kompakt_pruefen(".".join([fremder_kopf, rumpf, sig]))


def test_fremde_oder_kaputte_records_abgewiesen(signierte_records, wallet, fremde_wallet):
    fremd = record_signieren(signierte_records["0001"], fremde_wallet)
    with pytest.raises(AusstellFehler, match="anderer Schlüssel"):
        steerbook_ausstellen([signierte_records["0002"], fremd], wallet, JETZT)
    with pytest.raises(AusstellFehler, match="keine Sitzungsnachweise"):
        steerbook_ausstellen([], wallet, JETZT)


def test_entdoppeln_laengster_gewinnt(signierte_records, wallet):
    kurz = copy.deepcopy(signierte_records["0004"])
    kurz["transcript"]["lines"] = 3
    kurz["id"] = record_id(kurz)
    lang = signierte_records["0004"]
    assert entdoppeln([kurz, lang]) == [lang] == entdoppeln([lang, kurz])


def test_domain_filter(signierte_records, wallet):
    esco = "http://data.europa.eu/esco/occupation/f2b15a0e-e65a-438a-affb-29b9d50b77d1"
    mit = {**{k: v for k, v in signierte_records["0002"].items() if k != "proof"}, "domain": esco}
    mit["id"] = record_id(mit)
    mit = record_signieren(mit, wallet)
    nachweis, _ = steerbook_ausstellen([mit, signierte_records["0004"]], wallet, JETZT, domain=esco)
    assert len(nachweis["evidence"]) == 1
    assert nachweis["credentialSubject"]["achievement"]["alignment"][0]["targetUrl"] == esco
    assert _ob3_fehler(nachweis) == []


@pytest.mark.parametrize("z,n,erwartet", [
    (0, 0, "0.0"), (1, 3, "0.3"), (2, 3, "0.7"), (5, 40, "0.1"), (3, 20, "0.2"),
    (100, 1, "100.0"), (150, 3600, "0.0"), (180, 3600, "0.1"),
])
def test_zehntel(z, n, erwartet):
    assert zehntel(z, n) == erwartet


# -- Widerruf -----------------------------------------------------------------------------------

def test_bitfolge_nach_w3c():
    kodiert = kodieren({0, 9, EINTRAEGE - 1})
    roh = gzip.decompress(b64url_dekodieren(kodiert[1:]))
    assert kodiert[0] == "u" and len(roh) == 16384
    assert roh[0] == 0x80 and roh[1] == 0x40 and roh[-1] == 0x01  # Index 0 = linkes Bit
    assert bit(kodiert, 0) and bit(kodiert, 9) and not bit(kodiert, 1)


def test_widerruf_in_signierter_liste(tmp_path, wallet, drei):
    url = "https://beispiel.invalid/steerbook/status.jwt"
    eintrag = eintrag_vergeben(tmp_path, url)
    assert eintrag["statusListIndex"] == "0" and eintrag["type"] == "BitstringStatusListEntry"
    nachweis, _ = steerbook_ausstellen(drei, wallet, JETZT, status=eintrag)
    assert _ob3_fehler(nachweis) == []
    _, liste = kompakt_pruefen(liste_ausstellen(tmp_path, wallet, JETZT))
    assert not bit(liste["credentialSubject"]["encodedList"], 0)
    widerrufen(tmp_path, 0)
    _, liste = kompakt_pruefen(liste_ausstellen(tmp_path, wallet, JETZT))
    assert bit(liste["credentialSubject"]["encodedList"], 0)
    assert liste["type"] == ["VerifiableCredential", "BitstringStatusListCredential"]
    with pytest.raises(ValueError):
        widerrufen(tmp_path, 5)
    with pytest.raises(ValueError):
        eintrag_vergeben(tmp_path, "http://unsicher.invalid/x")
