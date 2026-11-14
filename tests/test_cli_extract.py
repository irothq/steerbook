# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 2: Befehlszeile `extract` und Prüfstand-Adapter, als echter Prozess."""

from __future__ import annotations

import json
import subprocess
import sys

import yaml
from hilfen import WURZEL
from korpus_abgleich import abweichungen

KORPUS = WURZEL / "korpus" / "steerbook-cc"


def _steerbook(*args, eingabe: str | None = None):
    return subprocess.run(
        [sys.executable, "-m", "steerbook.cli", *args], input=eingabe, capture_output=True,
        text=True, cwd=WURZEL, env={"PYTHONPATH": str(WURZEL / "src"), "PATH": "/usr/bin:/bin"},
    )


def test_extract_gibt_gueltigen_nachweis():
    r = _steerbook("extract", str(KORPUS / "daten" / "0002.jsonl"), "--salz-hex", "00" * 32)
    assert r.returncode == 0, r.stderr
    record = json.loads(r.stdout)
    assert record["human"]["rejections"] == 1


def test_extract_meldet_fremde_datei(tmp_path):
    leer = tmp_path / "x.jsonl"
    leer.write_text('{"foo": 1}\n')
    r = _steerbook("extract", str(leer), "--salz-hex", "00" * 32)
    assert r.returncode == 2 and "keine Zeitstempel" in r.stderr


def test_pruefstand_adapter_mit_fall():
    fall = yaml.safe_load((KORPUS / "faelle" / "0010.yaml").read_text(encoding="utf-8"))
    anfrage = {"eingabe": fall["eingabe"],
               "dateien": {d["name"]: d["pfad"] for d in fall["dateien"]}}
    r = _steerbook("pruefstand-adapter", "--basis", str(KORPUS), eingabe=json.dumps(anfrage))
    assert r.returncode == 0, r.stderr
    assert abweichungen(json.loads(r.stdout), fall["erwartet"]) == []
