# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 12: Die Beispiele im Repository sind gültig, prüfbar und frei von privatem Material;
das Erzeugungsskript läuft."""

from __future__ import annotations

import importlib.util
import json
from datetime import UTC, datetime

from hilfen import WURZEL, ob3_schema
from jsonschema import Draft201909Validator, FormatChecker

from steerbook.beweis import record_pruefen
from steerbook.jws import kompakt_pruefen
from steerbook.pruefen import nachweis_pruefen

B = WURZEL / "beispiele"
PRUEFZEIT = datetime(2026, 11, 12, 12, 0, 0, tzinfo=UTC)


def _records(ordner):
    return [json.loads(p.read_text()) for p in sorted((B / ordner).glob("*.json"))]


def _pruefen(name: str, ordner: str):
    jwt = (B / f"{name}.jwt").read_text().strip()
    records = _records(ordner)
    bericht = nachweis_pruefen(jwt, jetzt=PRUEFZEIT, records=records)
    assert bericht.gueltig, bericht.zeilen()
    assert ("ok", "Belege") in [(s, t) for s, t, _ in bericht.befunde]
    _, nl = kompakt_pruefen(jwt)
    nachweis = json.loads((B / f"{name}.json").read_text())
    assert {k: v for k, v in nl.items() if k not in ("iss", "jti", "nbf", "exp", "sub")} == nachweis
    v = Draft201909Validator(ob3_schema(), format_checker=FormatChecker())
    assert [f.message for f in v.iter_errors(nachweis)] == []
    kid = nl["iss"] + "#0"
    for r in records:
        assert record_pruefen(r, kid=kid) == []
    return bericht


def test_steerbook_beispiel():
    b = _pruefen("steerbook", "records")
    assert b.werte["sitzungen"] == "3" and b.werte["korrekturquote"] == "40.0"


def test_aufsicht_beispiel():
    b = _pruefen("aufsicht", "aufsicht-records")
    assert b.werte["stufe"] == "1" and b.werte["sitzungen"] == "20"


def test_trailer_beispiel():
    zeilen = (B / "trailer.txt").read_text().splitlines()
    assert zeilen[0].startswith("Tool use: claude-code") and zeilen[-2].startswith("Assisted-by:")


def test_kein_privates_material():
    for p in B.rglob("*"):
        if p.is_file():
            text = p.read_text(encoding="utf-8", errors="replace")
            assert "PRIVATE KEY" not in text and '"d":' not in text and "salz_hex" not in text, p


def test_spezifikation_beschreibt_jedes_feld():
    from steerbook.validieren import schema

    spec = (WURZEL / "docs" / "SPEC.md").read_text(encoding="utf-8")
    s = schema("record")
    namen = set(s["properties"])
    for teil in ("human", "agent", "other_prompts", "outcome", "transcript", "extractor"):
        namen |= set(s["properties"][teil]["properties"])
    fehlt = sorted(n for n in namen if f"`{n}`" not in spec)
    assert fehlt == [], f"in docs/SPEC.md nicht beschrieben: {fehlt}"


def test_erzeugen_laeuft(tmp_path):
    spec = importlib.util.spec_from_file_location("erzeugen", B / "erzeugen.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    modul.erzeugen(tmp_path)
    jwt = (tmp_path / "steerbook.jwt").read_text().strip()
    records = [json.loads(p.read_text()) for p in (tmp_path / "records").glob("*.json")]
    assert nachweis_pruefen(jwt, jetzt=PRUEFZEIT, records=records).gueltig
