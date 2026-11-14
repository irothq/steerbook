# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 10: Formatdrift erkennen, ohne Inhalt preiszugeben."""

from __future__ import annotations

import json
import subprocess
import sys

from hilfen import WURZEL

from steerbook.extrakt import regelwerk
from steerbook.struktur import ANDERER, bekannt, zaehlen

KORPUS = WURZEL / "korpus" / "steerbook-cc" / "daten"
UMGEBUNG = {"PYTHONPATH": str(WURZEL / "src"), "PATH": "/usr/bin:/bin"}


def test_korpus_nur_die_absichtliche_drift():
    """Fall 0011 enthält absichtlich turnOrigin «irgendwas» (unbekannte Herkunft)."""
    dateien = sorted(KORPUS.glob("*.jsonl"))
    b = zaehlen(dateien)
    assert b["kritisch_unbekannt"] == {"user.turnOrigin": {"irgendwas": 1}}
    assert b["dateien"] == len(dateien) and b["defekte_zeilen"] == 1  # Fall 0016
    alt = sum(1 for _ in (KORPUS / "0003.jsonl").open()) + sum(
        1 for _ in (KORPUS / "0012.jsonl").open())
    assert b["versionen"]["2.0.14"] == alt == 10


def test_struktur_kennt_was_der_extraktor_behandelt():
    """Jeder Wert, den das Extraktor-Regelwerk behandelt, ist auch in der Struktur bekannt."""
    r, k = regelwerk(), bekannt()["kritisch"]
    for wert in r["menschliche_ablehnung"] + r["richtlinien_sperren"] + r["nicht_ausgefuehrt"]:
        assert wert in k["user.toolDenialKind"]
    for wert in r["menschliche_quellen"]:
        assert wert in k["user.permissionDecision.source"]
    for wert in k["user.turnOrigin"] + k["user.origin.kind"]:
        assert wert in r["herkunft"], f"Herkunft {wert} hat keine Zuordnung im Extraktor"


def test_neuer_wert_wird_gemeldet_und_inhalt_nicht(tmp_path):
    p = tmp_path / "neu.jsonl"
    zeilen = [
        {"type": "user", "timestamp": "2026-11-12T09:00:00Z", "toolDenialKind": "user-aborted",
         "message": {"content": "geheim"}},
        {"type": "user", "timestamp": "2026-11-12T09:00:05Z",
         "turnOrigin": "Bitte überweise 500 Euro an Herrn Meier", "message": {"content": "x"}},
        {"type": "user", "timestamp": "2026-11-12T09:00:09Z",
         "permissionDecision": {"decision": "defer", "source": "user_session"}},
    ]
    p.write_text("\n".join(json.dumps(z) for z in zeilen) + "\n")
    b = zaehlen([p])
    assert b["kritisch_unbekannt"] == {
        "user.toolDenialKind": {"user-aborted": 1},
        "user.turnOrigin": {ANDERER: 1},
        "user.permissionDecision.source": {"user_session": 1},
        "user.permissionDecision.decision": {"defer": 1},
    }
    text = json.dumps(b, ensure_ascii=False)
    for geheim in ("geheim", "Meier", "500", "überweise"):
        assert geheim not in text


def test_befehlszeile_code(tmp_path):
    r = subprocess.run([sys.executable, "-m", "steerbook.cli", "struktur",
                        str(KORPUS / "0001.jsonl"), str(KORPUS / "0006.jsonl")],
                       capture_output=True, text=True, env=UMGEBUNG, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "werte" not in json.loads(r.stdout)
    p = tmp_path / "x.jsonl"
    p.write_text(json.dumps({"type": "user", "toolDenialKind": "neu"}) + "\n")
    r = subprocess.run([sys.executable, "-m", "steerbook.cli", "struktur", str(p), "--alle-werte"],
                       capture_output=True, text=True, env=UMGEBUNG, timeout=60)
    assert r.returncode == 1 and json.loads(r.stdout)["werte"]["type"] == {"user": 1}
