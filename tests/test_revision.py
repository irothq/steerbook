# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Revision 13.11.2026: Fehler, die beim Durchlesen des Codes aufgefallen sind.

Jeder Fehler hat hier seine Prüfung; sie wurde vor der Korrektur geschrieben und war rot.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import shutil
import stat
from pathlib import Path

import pytest
from hilfen import WURZEL, grund_record

from steerbook import cli
from steerbook.extrakt import aus_claude_code
from steerbook.kanon import b64url, b64url_dekodieren
from steerbook.statusliste import DATEI as STATUS_DATEI
from steerbook.statusliste import eintrag_vergeben, liste_ausstellen, widerrufen
from steerbook.validieren import pruefe_record
from steerbook.wallet import DATEI as WALLET_DATEI
from steerbook.wallet import Wallet
from steerbook.warteschlange import FEHLER, IN_ARBEIT, WARTESCHLANGE, abarbeiten, einreihen

KORPUS = WURZEL / "korpus" / "steerbook-cc" / "daten"
SALZ = bytes(16)


def _zeile(zeit: str) -> str:
    return json.dumps({"type": "user", "timestamp": zeit, "sessionId": "s", "turnOrigin": "human",
                       "message": {"role": "user", "content": "hallo"}})


def _heim_mit_wallet(tmp_path: Path, wallet) -> Path:
    heim = tmp_path / "heim"
    heim.mkdir()
    shutil.copy(wallet.ort / WALLET_DATEI, heim / WALLET_DATEI)
    return heim


def _fehler(heim: Path) -> list[dict]:
    pfad = heim / FEHLER
    return [json.loads(z) for z in pfad.read_text().splitlines()] if pfad.exists() else []


def _melden(zeilen: list[str]) -> str:
    return "\n".join(zeilen) + "\n"


# -- Zeitstempel am Rand des darstellbaren Bereichs ---------------------------------------------

@pytest.mark.parametrize("zeit", ["9999-12-31T23:59:59-05:00", "0001-01-01T00:00:00+05:00"])
def test_zeitstempel_ausserhalb_des_bereichs_stuerzt_nicht(tmp_path, zeit):
    """Gültig für `fromisoformat`, aber in UTC Jahr 0 oder 10000: zählt als nicht vorhanden."""
    log = tmp_path / "x.jsonl"
    log.write_text(_melden([_zeile("2026-11-06T09:00:00Z"), _zeile(zeit)]))
    r = aus_claude_code(log, SALZ)
    assert r["started"] == r["ended"] == "2026-11-06T09:00:00Z"


# -- Warteschlange ------------------------------------------------------------------------------

def test_unlesbares_protokoll_blockiert_die_warteschlange_nicht(tmp_path, wallet):
    heim = _heim_mit_wallet(tmp_path, wallet)
    ordner = tmp_path / "ist-ein-ordner.jsonl"
    ordner.mkdir()
    gut = KORPUS / "0002.jsonl"
    for pfad in (ordner, gut):
        einreihen(json.dumps({"session_id": "s", "transcript_path": str(pfad)}), heim)
    stand = abarbeiten(heim)
    assert (stand["fehler"], stand["neu"]) == (1, 1)
    assert [f["grund"] for f in _fehler(heim)] == ["nicht_lesbar"]
    assert len(list((heim / "records").glob("*.json"))) == 1
    assert not (heim / IN_ARBEIT).exists()


def test_beschaedigter_alter_nachweis_wird_ersetzt(tmp_path, wallet):
    heim = _heim_mit_wallet(tmp_path, wallet)
    gut = KORPUS / "0002.jsonl"
    ref = aus_claude_code(gut, wallet.salz)["session_ref"]
    (heim / "records").mkdir()
    (heim / "records" / f"{ref}.json").write_text("{kaputt")
    einreihen(json.dumps({"session_id": "s", "transcript_path": str(gut)}), heim)
    stand = abarbeiten(heim)
    assert stand["fehler"] == 0
    assert json.loads((heim / "records" / f"{ref}.json").read_text())["session_ref"] == ref


def test_unerwarteter_fehler_wird_festgehalten_und_blockiert_nicht(tmp_path, wallet):
    heim = _heim_mit_wallet(tmp_path, wallet)
    for name in ("0001", "0002"):
        einreihen(json.dumps({"session_id": name,
                              "transcript_path": str(KORPUS / f"{name}.jsonl")}), heim)
    aufrufe = []

    def signieren(record, w):
        aufrufe.append(1)
        if len(aufrufe) == 1:
            raise RuntimeError("Schluessel weg")
        return record

    stand = abarbeiten(heim, signieren=signieren)
    assert (stand["fehler"], stand["neu"]) == (1, 1)
    assert [f["grund"] for f in _fehler(heim)] == ["unerwartet:RuntimeError"]


def test_kaputte_wallet_hinterlaesst_eine_spur(tmp_path):
    """Der Hintergrundlauf hat keine Ausgabe: ohne Eintrag in fehler.jsonl bliebe es unsichtbar."""
    heim = tmp_path / "heim"
    heim.mkdir()
    (heim / WALLET_DATEI).write_text("{kaputt")
    einreihen(json.dumps({"session_id": "s", "transcript_path": str(KORPUS / "0002.jsonl")}), heim)
    with pytest.raises(ValueError, match="Wallet"):
        abarbeiten(heim)
    assert [f["grund"] for f in _fehler(heim)] == ["wallet_unlesbar"]
    assert (heim / WARTESCHLANGE).exists()  # nichts verloren


def test_liegengebliebene_arbeit_und_neue_eintraege_in_einem_lauf(tmp_path, wallet):
    heim = _heim_mit_wallet(tmp_path, wallet)
    alt = json.dumps({"session_id": "a", "transcript_path": str(KORPUS / "0001.jsonl")})
    neu = json.dumps({"session_id": "b", "transcript_path": str(KORPUS / "0002.jsonl")})
    (heim / IN_ARBEIT).write_text(alt + "\n")  # ein früherer Lauf brach ab
    (heim / WARTESCHLANGE).write_text(neu + "\n")
    stand = abarbeiten(heim)
    assert stand["verarbeitet"] == 2
    assert len(list((heim / "records").glob("*.json"))) == 2
    assert not (heim / WARTESCHLANGE).exists() and not (heim / IN_ARBEIT).exists()


def test_relativer_pfad_wird_absolut_eingereiht(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    eintrag = einreihen(json.dumps({"transcript_path": "logs/x.jsonl"}), tmp_path / "heim")
    assert eintrag["transcript_path"] == str(Path.cwd() / "logs" / "x.jsonl")


@pytest.mark.parametrize("eingabe", ["[1, 2]", "42", "null", '"text"'])
def test_hook_eingabe_ohne_objekt_meldet_verstaendlich(tmp_path, eingabe):
    with pytest.raises(ValueError, match="Objekt"):
        einreihen(eingabe, tmp_path)


# -- Widerruf -----------------------------------------------------------------------------------

def test_negativer_index_vergiftet_den_zustand_nicht(tmp_path, wallet):
    eintrag_vergeben(tmp_path, "https://beispiel.invalid/status.jwt")
    with pytest.raises(ValueError):
        widerrufen(tmp_path, -1)
    stand = json.loads((tmp_path / STATUS_DATEI).read_text())
    assert stand["widerrufen"] == []
    from datetime import UTC, datetime
    assert liste_ausstellen(tmp_path, wallet, datetime(2026, 11, 13, tzinfo=UTC))


@pytest.mark.parametrize("url", ["https://", "https://a.example/s#teil", "https://a b.example/s",
                                 "http://a.example/s", "https:///pfad"])
def test_statusadresse_wird_geprueft(tmp_path, url):
    with pytest.raises(ValueError):
        eintrag_vergeben(tmp_path, url)
    assert not (tmp_path / STATUS_DATEI).exists()


def test_fehlgeschlagenes_ausstellen_verbraucht_keinen_statusindex(tmp_path, wallet):
    heim = _heim_mit_wallet(tmp_path, wallet)
    (heim / "records").mkdir()
    code = cli.main(["--heim", str(heim), "ausstellen", "--status-url",
                     "https://beispiel.invalid/s.jwt", "-o", str(tmp_path / "x.jwt")])
    assert code == 2
    pfad = heim / STATUS_DATEI
    assert not pfad.exists() or json.loads(pfad.read_text())["naechster"] == 0


# -- Befehlszeile: verständliche Meldungen statt Traceback ---------------------------------------

def _lauf(capsys, *args) -> tuple[int, str, str]:
    code = cli.main([str(a) for a in args])
    aus = capsys.readouterr()
    return code, aus.out, aus.err


@pytest.mark.parametrize("fall", ["fehlt", "ordner", "salz", "zeit_extract", "pruefen_ascii",
                                  "pruefen_fehlt", "trailer_json", "records_kaputt"])
def test_befehlszeile_meldet_statt_traceback(tmp_path, capsys, wallet, fall):
    heim = _heim_mit_wallet(tmp_path, wallet)
    log = KORPUS / "0002.jsonl"
    kaputt = tmp_path / "kaputt.json"
    kaputt.write_text("{kein json")
    umlaut = tmp_path / "umlaut.jwt"
    umlaut.write_bytes("Übung".encode())
    ordner = tmp_path / "records"
    ordner.mkdir()
    (ordner / "0001.json").write_text("{kein json")
    args = {
        "fehlt": ["extract", tmp_path / "gibt-es-nicht.jsonl", "--salz-hex", "00" * 16],
        "ordner": ["extract", tmp_path, "--salz-hex", "00" * 16],
        "salz": ["extract", log, "--salz-hex", "zz"],
        "zeit_extract": ["ausstellen", "--zeitpunkt", "gestern", "--records", ordner],
        "pruefen_ascii": ["pruefen", umlaut],
        "pruefen_fehlt": ["pruefen", tmp_path / "nein.jwt"],
        "trailer_json": ["trailer", kaputt],
        "records_kaputt": ["ausstellen", "--records", ordner, "-o", tmp_path / "x.jwt"],
    }[fall]
    code, _, err = _lauf(capsys, "--heim", heim, *args)
    assert code == 2, err
    assert err.startswith("FEHLER: ") and "Traceback" not in err
    hinweis = {"fehlt": "gibt-es-nicht.jsonl", "ordner": str(tmp_path), "salz": "Salz",
               "zeit_extract": "gestern", "pruefen_ascii": "umlaut.jwt",
               "pruefen_fehlt": "nein.jwt", "trailer_json": "kaputt.json",
               "records_kaputt": "0001.json"}[fall]
    assert hinweis in err


def test_extract_meldet_die_neue_wallet(tmp_path, capsys):
    heim = tmp_path / "neu"
    code, out, err = _lauf(capsys, "--heim", heim, "extract", KORPUS / "0001.jsonl")
    assert code == 0 and json.loads(out)["schema"] == "steerbook/record/v0.1"
    assert "Wallet angelegt" in err and str(heim) in err
    modus = stat.S_IMODE(os.stat(heim / WALLET_DATEI).st_mode)
    assert modus == 0o600
    _, _, err2 = _lauf(capsys, "--heim", heim, "extract", KORPUS / "0001.jsonl")
    assert "Wallet angelegt" not in err2


def test_extract_weist_ungueltiges_fachgebiet_ab(tmp_path, capsys):
    code, out, err = _lauf(capsys, "extract", KORPUS / "0001.jsonl", "--salz-hex", "00" * 16,
                           "--domain", "kein-uri")
    assert code == 2 and out == "" and "domain" in err


def test_struktur_ohne_protokolle_ist_kein_erfolg(tmp_path, capsys):
    leer = tmp_path / "leer"
    leer.mkdir()
    code, out, err = _lauf(capsys, "struktur", leer)
    assert code == 2 and "keine Protokolle" in err and out == ""


# -- Wallet -------------------------------------------------------------------------------------

def test_kaputte_wallet_meldet_ort_und_grund(tmp_path):
    (tmp_path / WALLET_DATEI).write_text("{kaputt")
    with pytest.raises(ValueError, match=WALLET_DATEI):
        Wallet.laden(tmp_path)
    (tmp_path / WALLET_DATEI).write_text(json.dumps({"schema": "steerbook/wallet/v0.1"}))
    with pytest.raises(ValueError, match="salz_hex"):
        Wallet.laden(tmp_path)


def test_gleichzeitig_angelegte_wallet_wird_geladen(tmp_path, wallet, monkeypatch):
    heim = _heim_mit_wallet(tmp_path, wallet)
    echt = Path.exists
    monkeypatch.setattr(Path, "exists",
                        lambda self: False if self.name == WALLET_DATEI else echt(self))
    assert Wallet.oeffnen(heim).did == wallet.did  # kein FileExistsError


def test_wallet_mit_offenen_rechten_warnt(tmp_path, wallet):
    heim = _heim_mit_wallet(tmp_path, wallet)
    os.chmod(heim / WALLET_DATEI, 0o644)
    with pytest.warns(UserWarning, match="andere"):
        Wallet.laden(heim)
    assert stat.S_IMODE(os.stat(heim / WALLET_DATEI).st_mode) == 0o644  # nichts verändert


# -- Zeichenketten aus dem Protokoll ------------------------------------------------------------

def test_loses_unicode_ersatzzeichen_in_sitzung_und_ordner_stuerzt_nicht(tmp_path):
    """JSON darf `\\ud800` enthalten; das ist kein gültiges UTF-8 und ließ das Salzen abstürzen."""
    log = tmp_path / "x.jsonl"
    zeile = {"type": "user", "timestamp": "2026-11-06T09:00:00Z", "sessionId": "\ud800ab",
             "cwd": "/p/\udfff", "turnOrigin": "human",
             "message": {"role": "user", "content": "hallo"}}
    log.write_text(json.dumps(zeile) + "\n")  # ensure_ascii: die Datei selbst ist reines ASCII
    r = aus_claude_code(log, SALZ)
    erwartet = hmac.new(SALZ, "sitzung:\ud800ab".encode("utf-8", "surrogatepass"),
                        hashlib.sha256).hexdigest()[:32]
    assert r["session_ref"] == erwartet
    zeile["sessionId"] = "\ud801ab"
    log.write_text(json.dumps(zeile) + "\n")
    assert aus_claude_code(log, SALZ)["session_ref"] != erwartet


# -- Datumsangaben, die das Muster erfüllen, aber keinen Tag bezeichnen -------------------------

@pytest.mark.parametrize("feld", ["started", "ended"])
@pytest.mark.parametrize("wert", ["2026-02-30T00:00:00Z", "2026-13-01T00:00:00Z",
                                  "2026-11-06T24:00:00Z", "2026-11-06T09:60:00Z"])
def test_unmoegliches_datum_ist_ein_befund_kein_absturz(feld, wert):
    record = grund_record(**{feld: wert})
    befunde = pruefe_record(record)
    assert [b.ort for b in befunde] == [f"/{feld}"] and "Datum" in befunde[0].text


# -- Base64url streng ---------------------------------------------------------------------------

@pytest.mark.parametrize("text", ["YWJj!!!!ZA", "YWJjZB", "YWJjZ", "YWJj\n", "YWJj=", "YW Jj",
                                  "YWJj+/", "ÄÖÜ"])
def test_base64url_lehnt_alles_ausser_der_kanonischen_form_ab(text):
    with pytest.raises(ValueError):
        b64url_dekodieren(text)


def test_base64url_rundreise():
    for n in range(0, 40):
        daten = bytes(range(n, 2 * n))
        assert b64url_dekodieren(b64url(daten)) == daten
    assert b64url_dekodieren("YWJjZA") == b"abcd"


def test_abarbeiten_zeigt_wo_die_fehler_stehen(tmp_path, wallet, capsys):
    heim = _heim_mit_wallet(tmp_path, wallet)
    einreihen(json.dumps({"session_id": "s", "transcript_path": str(tmp_path / "weg.jsonl")}), heim)
    code, out, err = _lauf(capsys, "--heim", heim, "abarbeiten")
    assert code == 1 and json.loads(out)["fehler"] == 1
    assert "fehler.jsonl" in err and str(heim) in err


# -- Befehlszeile: Überblick, Version, Hilfe ----------------------------------------------------

def test_status_zeigt_was_ankommt(tmp_path, wallet, capsys):
    from steerbook.beweis import record_signieren

    heim = _heim_mit_wallet(tmp_path, wallet)
    einreihen(json.dumps({"session_id": "a", "transcript_path": str(KORPUS / "0002.jsonl")}), heim)
    einreihen(json.dumps({"session_id": "b", "transcript_path": str(tmp_path / "weg.jsonl")}), heim)
    abarbeiten(heim, signieren=record_signieren)
    einreihen(json.dumps({"session_id": "c", "transcript_path": str(KORPUS / "0001.jsonl")}), heim)
    code, out, _ = _lauf(capsys, "--heim", heim, "status", "--json")
    s = json.loads(out)
    assert code == 0
    assert s["wallet"] == wallet.did
    assert (s["nachweise"], s["signiert"]) == (1, 1)
    assert s["letzter_beginn"] == "2026-11-06"
    assert (s["wartend"], s["in_arbeit"]) == (1, 0)
    assert s["fehler"] == {"protokoll_fehlt": 1}
    _, text, _ = _lauf(capsys, "--heim", heim, "status")
    assert "Sitzungsnachweise: 1" in text and "protokoll_fehlt: 1" in text


def test_status_legt_keine_wallet_an(tmp_path, capsys):
    heim = tmp_path / "leer"
    code, out, err = _lauf(capsys, "--heim", heim, "status", "--json")
    assert code == 0 and json.loads(out)["wallet"] is None and err == ""
    assert not heim.exists()


def test_version_und_hilfe_ohne_argumente(capsys):
    with pytest.raises(SystemExit) as e:
        cli.main(["--version"])
    assert e.value.code == 0 and capsys.readouterr().out.startswith("steerbook 0.")
    code, out, _ = _lauf(capsys)
    assert code == 0 and "ausstellen" in out and "status" in out


# -- Nachzählen aus Protokollen -----------------------------------------------------------------

def _nachweis(signierte_records, wallet):
    from pruef_faelle import JETZT

    from steerbook.ausstellen import steerbook_ausstellen

    drei = [signierte_records[n] for n in ("0002", "0004", "0010")]
    return drei, steerbook_ausstellen(drei, wallet, JETZT)[1], JETZT


def _stufen(bericht) -> list[tuple[str, str]]:
    return [(s, t) for s, t, _ in bericht.befunde]


def test_protokolle_in_unterordnern_werden_gefunden(tmp_path, signierte_records, wallet):
    """Claude Code legt die Protokolle als <Ordner>/<Projekt>/<uuid>.jsonl ab."""
    from steerbook.pruefen import nachweis_pruefen

    drei, jwt, jetzt = _nachweis(signierte_records, wallet)
    for nr, ordner in zip(("0002", "0004", "0010"), ("projekt-a", "projekt-b", "projekt-a"),
                          strict=True):
        (tmp_path / ordner).mkdir(exist_ok=True)
        shutil.copy(KORPUS / f"{nr}.jsonl", tmp_path / ordner)
    b = nachweis_pruefen(jwt, jetzt=jetzt, records=drei, protokolle=tmp_path)
    assert ("ok", "Reproduzierbar") in _stufen(b), b.zeilen()


def test_unlesbare_datei_im_protokollordner_stoppt_die_pruefung_nicht(
        tmp_path, signierte_records, wallet):
    from steerbook.pruefen import nachweis_pruefen

    drei, jwt, jetzt = _nachweis(signierte_records, wallet)
    for nr in ("0002", "0004", "0010"):
        shutil.copy(KORPUS / f"{nr}.jsonl", tmp_path)
    (tmp_path / "ordner-mit-endung.jsonl").mkdir()
    b = nachweis_pruefen(jwt, jetzt=jetzt, records=drei, protokolle=tmp_path)
    assert ("ok", "Reproduzierbar") in _stufen(b), b.zeilen()


def test_protokollordner_der_nicht_existiert_ist_ein_fehler(tmp_path, capsys, wallet):
    jwt = tmp_path / "x.jwt"
    jwt.write_text("a.b.c\n")
    code, _, err = _lauf(capsys, "pruefen", jwt, "--protokolle", tmp_path / "tippfehler")
    assert code == 2 and "tippfehler" in err and "kein Ordner" in err


# -- Eine einzige riesige Zeile -----------------------------------------------------------------

def test_riesige_zeile_wird_nicht_geladen_aber_gezaehlt_und_gehasht(tmp_path, monkeypatch):
    from steerbook import extrakt

    monkeypatch.setattr(extrakt, "LINIE_MAX", 1000)
    gut = _zeile("2026-11-06T09:00:00Z").encode()
    riesig = b'{"type":"user","x":"' + b"a" * 5000 + b'"}'
    daten = gut + b"\n" + riesig + b"\n" + gut.replace(b"09:00:00", b"09:00:07") + b"\n"
    log = tmp_path / "x.jsonl"
    log.write_bytes(daten)
    r = aus_claude_code(log, SALZ)
    assert (r["transcript"]["lines"], r["transcript"]["invalid_lines"]) == (3, 1)
    assert r["transcript"]["bytes"] == len(daten)
    assert r["transcript"]["sha256"] == hashlib.sha256(daten).hexdigest()
    assert r["human"]["prompts"] == 2 and r["active_seconds"] == 7


def test_riesige_zeile_ohne_zeilenende_am_dateiende(tmp_path, monkeypatch):
    from steerbook import extrakt

    monkeypatch.setattr(extrakt, "LINIE_MAX", 1000)
    daten = _zeile("2026-11-06T09:00:00Z").encode() + b"\n" + b"b" * 4321
    log = tmp_path / "x.jsonl"
    log.write_bytes(daten)
    r = aus_claude_code(log, SALZ)
    assert (r["transcript"]["lines"], r["transcript"]["invalid_lines"]) == (2, 1)
    assert r["transcript"]["bytes"] == len(daten)


# -- Zeilenumbruch am Ende: `$` des Python-Regex lässt ihn durch -----------------------------------

@pytest.mark.parametrize("aenderung, ort", [
    ({"tool": {"name": "claude-code\n", "version": "2.1.257"}}, "/tool/name"),
    ({"tool": {"name": "claude-code", "version": "2.1.257\n"}}, "/tool/version"),
    ({"models": ["claude-opus-5-5\n"]}, "/models/0"),
    ({"domain": "http://data.europa.eu/esco/occupation/1234\n"}, "/domain"),
])
def test_steuerzeichen_im_nachweis_werden_abgewiesen(aenderung, ort):
    """Sonst entstünde daraus ein zerrissener `Assisted-by:`-Trailer in der Commit-Nachricht."""
    from steerbook.validieren import record_id

    record = grund_record()
    record.update(aenderung)
    record["id"] = record_id(record)
    befunde = pruefe_record(record)
    assert [b.ort for b in befunde] == [ort] and "Steuerzeichen" in befunde[0].text
