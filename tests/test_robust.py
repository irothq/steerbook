# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 9: Der Extraktor stürzt bei keinem kaputten oder fremden Protokoll ab.

Jede Zeile des Korpus wird zufällig verändert (Werte durch andere Typen ersetzt, Felder
entfernt). Erlaubt sind nur zwei Ausgänge: ein gültiger Sitzungsnachweis oder ExtraktionsFehler.
"""

from __future__ import annotations

import json
import random

import pytest
from hilfen import WURZEL

from steerbook.extrakt import ExtraktionsFehler, aus_claude_code
from steerbook.validieren import pruefe_record

KORPUS = WURZEL / "korpus" / "steerbook-cc" / "daten"
FREMD = [None, 0, -1, 1.5, True, "", "x", [], [1, "a"], {}, {"a": 1}, "9999-99-99T99:99:99Z"]


def _verdrehen(wert, zufall: random.Random, tiefe: int = 0):
    if isinstance(wert, dict) and tiefe < 4:
        neu = {}
        for k, v in wert.items():
            wurf = zufall.random()
            if wurf < 0.08:
                continue  # Feld weg
            neu[k] = zufall.choice(FREMD) if wurf < 0.2 else _verdrehen(v, zufall, tiefe + 1)
        return neu
    if isinstance(wert, list) and tiefe < 4:
        return [_verdrehen(v, zufall, tiefe + 1) for v in wert]
    return wert


@pytest.mark.parametrize("samen", range(40))
def test_zufaellig_verdrehte_protokolle(tmp_path, samen):
    zufall = random.Random(samen)
    zeilen = []
    for datei in sorted(KORPUS.glob("*.jsonl")):
        for roh in datei.read_bytes().splitlines():
            try:
                o = json.loads(roh)
            except json.JSONDecodeError:
                zeilen.append(roh)
                continue
            zeilen.append(json.dumps(_verdrehen(o, zufall)).encode())
    pfad = tmp_path / "verdreht.jsonl"
    pfad.write_bytes(b"\n".join(zeilen) + b"\n")
    try:
        record = aus_claude_code(pfad, b"\x00" * 32)
    except ExtraktionsFehler:
        return
    assert pruefe_record(record) == []


@pytest.mark.parametrize("inhalt", [
    b"", b"\n\n", b"[]\n[1,2]\n", b'"text"\n', b"\xff\xfe\x00garbage\n", b"{" * 10000 + b"\n",
])
def test_fremde_dateien(tmp_path, inhalt):
    pfad = tmp_path / "x.jsonl"
    pfad.write_bytes(inhalt)
    with pytest.raises(ExtraktionsFehler):
        aus_claude_code(pfad, b"\x00" * 32)


def test_bom_und_crlf(tmp_path):
    roh = (KORPUS / "0002.jsonl").read_bytes()
    pfad = tmp_path / "bom.jsonl"
    pfad.write_bytes(b"\xef\xbb\xbf" + roh.replace(b"\n", b"\r\n"))
    a = aus_claude_code(pfad, b"\x00" * 32)
    b = aus_claude_code(KORPUS / "0002.jsonl", b"\x00" * 32)
    assert a["transcript"]["invalid_lines"] == 0
    assert (a["human"], a["agent"], a["outcome"]) == (b["human"], b["agent"], b["outcome"])
