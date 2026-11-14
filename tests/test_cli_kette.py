# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 4: ganze Kette über die Befehlszeile: Hook → abarbeiten (signiert) → ausstellen."""

from __future__ import annotations

import json
import subprocess
import sys

from hilfen import WURZEL

from steerbook.beweis import record_pruefen
from steerbook.jws import kompakt_pruefen
from steerbook.statusliste import bit
from steerbook.wallet import Wallet

KORPUS = WURZEL / "korpus" / "steerbook-cc" / "daten"
UMGEBUNG = {"PYTHONPATH": str(WURZEL / "src"), "PATH": "/usr/bin:/bin"}


def _steerbook(heim, *args, eingabe=None):
    r = subprocess.run([sys.executable, "-m", "steerbook.cli", "--heim", str(heim), *args],
                       input=eingabe, capture_output=True, text=True, env=UMGEBUNG, timeout=60)
    assert r.returncode == 0, r.stderr
    return r


def test_kette_hook_bis_nachweis(tmp_path):
    heim = tmp_path / "heim"
    for nr in ("0002", "0004", "0010"):
        hook = {"session_id": nr, "transcript_path": str(KORPUS / f"{nr}.jsonl"),
                "hook_event_name": "SessionEnd", "reason": "other"}
        _steerbook(heim, "hook-sessionend", "--ohne-abarbeiten", eingabe=json.dumps(hook))
    stand = json.loads(_steerbook(heim, "abarbeiten").stdout)
    assert stand["neu"] == 3 and stand["fehler"] == 0
    wallet = Wallet.laden(heim)
    for p in (heim / "records").glob("*.json"):
        assert record_pruefen(json.loads(p.read_text()), kid=wallet.kid) == []

    jwt_pfad, json_pfad = tmp_path / "w.jwt", tmp_path / "w.json"
    _steerbook(heim, "ausstellen", "-o", str(jwt_pfad), "--json", str(json_pfad),
              "--zeitpunkt", "2026-11-06T12:00:00Z",
              "--status-url", "https://beispiel.invalid/status.jwt")
    kopf, nutzlast = kompakt_pruefen(jwt_pfad.read_text())
    assert kopf["kid"] == wallet.kid and len(nutzlast["evidence"]) == 3
    assert json.loads(json_pfad.read_text())["id"] == nutzlast["jti"]
    index = int(nutzlast["credentialStatus"]["statusListIndex"])

    _steerbook(heim, "widerrufen", str(index))
    liste = tmp_path / "status.jwt"
    _steerbook(heim, "statusliste", "-o", str(liste), "--zeitpunkt", "2026-11-07T08:00:00Z")
    _, inhalt = kompakt_pruefen(liste.read_text())
    assert bit(inhalt["credentialSubject"]["encodedList"], index)


def test_ausstellen_ohne_records_meldet_fehler(tmp_path):
    r = subprocess.run([sys.executable, "-m", "steerbook.cli", "--heim", str(tmp_path),
                        "ausstellen", "-o", str(tmp_path / "x.jwt")],
                       capture_output=True, text=True, env=UMGEBUNG, timeout=60)
    assert r.returncode == 2 and "keine Sitzungsnachweise" in r.stderr
    assert not (tmp_path / "x.jwt").exists()
