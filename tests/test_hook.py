# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 3: Hook SessionEnd, Warteschlange, Hintergrundlauf, Wallet."""

from __future__ import annotations

import fcntl
import json
import os
import stat
import subprocess
import sys
import time

import pytest
from hilfen import WURZEL

from steerbook.kanon import b64url_dekodieren
from steerbook.wallet import DATEI, Wallet
from steerbook.warteschlange import FEHLER, WARTESCHLANGE, abarbeiten, einreihen

KORPUS = WURZEL / "korpus" / "steerbook-cc" / "daten"
UMGEBUNG = {"PYTHONPATH": str(WURZEL / "src"), "PATH": "/usr/bin:/bin"}


def _hook_json(pfad, sitzung="s-1") -> str:
    return json.dumps({"session_id": sitzung, "transcript_path": str(pfad), "cwd": "/x",
                       "hook_event_name": "SessionEnd", "reason": "prompt_input_exit"})


@pytest.fixture
def grosses_protokoll(tmp_path):
    """~50 MB: Korpusfall 0010 vielfach hintereinander."""
    teil = (KORPUS / "0010.jsonl").read_bytes()
    pfad = tmp_path / "gross.jsonl"
    with pfad.open("wb") as f:
        for _ in range(50 * 1024 * 1024 // len(teil) + 1):
            f.write(teil)
    return pfad


def test_hook_schnell_und_ohne_schwere_importe(tmp_path, grosses_protokoll):
    assert grosses_protokoll.stat().st_size >= 50 * 1024 * 1024
    heim = tmp_path / "heim"
    # Gemessen wird im Prozess, ab dem Import: der Start des Interpreters selbst schwankte auf
    # einem ausgelasteten Rechner bis 1,5 s und machte die Prüfung zufällig rot.
    code = ("import sys, time; t = time.monotonic(); from steerbook.cli import main; "
            f"main(['--heim', {str(heim)!r}, 'hook-sessionend', '--ohne-abarbeiten']); "
            "d = time.monotonic() - t; schwer = ('jsonschema', 'cryptography', 'yaml'); "
            "print(','.join(m for m in schwer if m in sys.modules) + '|' + str(d))")
    # Auch das Importieren von `json` dauerte unter Last über 0,4 s: es zählt die schnellste von
    # drei Läufen.
    dauern = []
    for _ in range(3):
        r = subprocess.run([sys.executable, "-c", code], input=_hook_json(grosses_protokoll),
                           capture_output=True, text=True, env=UMGEBUNG, timeout=30)
        assert r.returncode == 0, r.stderr
        schwer, dauer = r.stdout.strip().split("|")
        assert schwer == "", f"schwere Module geladen: {schwer}"
        dauern.append(float(dauer))
    assert min(dauern) < 0.5, f"Hook brauchte mindestens {min(dauern):.2f} s"
    zeilen = (heim / WARTESCHLANGE).read_text().splitlines()
    assert len(zeilen) == 3
    assert {json.loads(z)["transcript_path"] for z in zeilen} == {str(grosses_protokoll)}
    assert not (heim / "records").exists()


def test_hook_liest_das_protokoll_nicht(tmp_path):
    """Ohne Uhr: ist das Protokoll eine FIFO ohne Schreiber, bliebe jedes Lesen hängen."""
    fifo = tmp_path / "protokoll.jsonl"
    os.mkfifo(fifo)
    heim = tmp_path / "heim"
    r = subprocess.run(
        [sys.executable, "-m", "steerbook.cli", "--heim", str(heim), "hook-sessionend",
         "--ohne-abarbeiten"],
        input=_hook_json(fifo), capture_output=True, text=True, env=UMGEBUNG, timeout=30)
    assert r.returncode == 0, r.stderr
    eintrag = json.loads((heim / WARTESCHLANGE).read_text())
    assert eintrag["transcript_path"] == str(fifo)


def test_hook_stoert_nie(tmp_path):
    r = subprocess.run([sys.executable, "-m", "steerbook.cli", "--heim", str(tmp_path),
                        "hook-sessionend", "--ohne-abarbeiten"], input="kein json",
                       capture_output=True, text=True, env=UMGEBUNG, timeout=10)
    assert r.returncode == 0
    assert "nicht eingereiht" in r.stderr
    assert not (tmp_path / WARTESCHLANGE).exists()


def test_abarbeiten_entdoppelt_und_meldet_fehler(tmp_path):
    fremd = tmp_path / "fremd.jsonl"
    fremd.write_text('{"a": 1}\n')
    for pfad in (KORPUS / "0002.jsonl", KORPUS / "0002.jsonl", tmp_path / "fehlt.jsonl", fremd):
        einreihen(_hook_json(pfad), tmp_path)
    stand = abarbeiten(tmp_path)
    assert stand == {"verarbeitet": 3, "neu": 1, "ersetzt": 0, "fehler": 2, "gesperrt": False}
    assert len(list((tmp_path / "records").glob("*.json"))) == 1
    gruende = [json.loads(z)["grund"] for z in (tmp_path / FEHLER).read_text().splitlines()]
    assert gruende == ["protokoll_fehlt", "kein_protokoll"]
    assert not (tmp_path / WARTESCHLANGE).exists()
    assert abarbeiten(tmp_path)["verarbeitet"] == 0


def test_fortgesetzte_sitzung_ersetzt_nachweis(tmp_path):
    protokoll = tmp_path / "s.jsonl"
    zeilen = (KORPUS / "0004.jsonl").read_bytes().splitlines(keepends=True)
    protokoll.write_bytes(b"".join(zeilen[:4]))
    einreihen(_hook_json(protokoll), tmp_path)
    assert abarbeiten(tmp_path)["neu"] == 1
    protokoll.write_bytes(b"".join(zeilen))
    einreihen(_hook_json(protokoll), tmp_path)
    assert abarbeiten(tmp_path)["ersetzt"] == 1
    (record,) = [json.loads(p.read_text()) for p in (tmp_path / "records").glob("*.json")]
    assert record["human"]["corrections"] == 1
    protokoll.write_bytes(b"".join(zeilen[:2]))  # kürzer: ersetzt nicht
    einreihen(_hook_json(protokoll), tmp_path)
    assert abarbeiten(tmp_path)["ersetzt"] == 0
    (record,) = [json.loads(p.read_text()) for p in (tmp_path / "records").glob("*.json")]
    assert record["human"]["corrections"] == 1


def test_sperre_verhindert_zweiten_lauf(tmp_path):
    einreihen(_hook_json(KORPUS / "0001.jsonl"), tmp_path)
    with (tmp_path / ".sperre").open("w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        assert abarbeiten(tmp_path)["gesperrt"] is True
    assert abarbeiten(tmp_path)["neu"] == 1


def test_hook_mit_hintergrundlauf(tmp_path, grosses_protokoll):
    r = subprocess.run([sys.executable, "-m", "steerbook.cli", "--heim", str(tmp_path),
                        "hook-sessionend"], input=_hook_json(grosses_protokoll),
                       capture_output=True, text=True, env=UMGEBUNG, timeout=10)
    assert r.returncode == 0, r.stderr
    ende = time.monotonic() + 60
    while time.monotonic() < ende and not list((tmp_path / "records").glob("*.json")):
        time.sleep(0.2)
    (record,) = [json.loads(p.read_text()) for p in (tmp_path / "records").glob("*.json")]
    assert record["transcript"]["bytes"] == grosses_protokoll.stat().st_size
    assert record["outcome"]["commits"] == 2  # gleiche tool_use_ids: einmal gezählt


def test_wallet_einmalig_und_nur_fuer_die_person(tmp_path):
    w = Wallet.anlegen(tmp_path)
    assert stat.S_IMODE(os.stat(tmp_path / DATEI).st_mode) == 0o600
    with pytest.raises(FileExistsError):
        Wallet.anlegen(tmp_path)
    assert Wallet.oeffnen(tmp_path).did == w.did and Wallet.laden(tmp_path).salz == w.salz
    jwk = json.loads(b64url_dekodieren(w.did.removeprefix("did:jwk:")))
    assert set(jwk) == {"kty", "n", "e"} and jwk["kty"] == "RSA"
    assert w.kid == w.did + "#0"
