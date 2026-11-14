# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 2: Korpus `steerbook-cc` im Prüfstand-Schema v1 und der Extraktor dagegen."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest
import yaml
from hilfen import WURZEL
from jsonschema import Draft202012Validator, FormatChecker
from korpus_abgleich import abweichungen

from steerbook.extrakt import aus_claude_code
from steerbook.validieren import pruefe_record

KORPUS = WURZEL / "korpus" / "steerbook-cc"
SCHEMA = WURZEL / "tests" / "daten" / "pruefstand"
# Das Schwesterprojekt Prüfstand heißt seit 13.11.2026 Conformbench;
# das Schema bleibt `pruefstand/fall/v1`.
NACHBAR = next((WURZEL.parent / "01-pruefstand" / "src" / p / "schema"
                for p in ("conformbench", "pruefstand")
                if (WURZEL.parent / "01-pruefstand" / "src" / p / "schema").exists()),
               WURZEL.parent / "01-pruefstand" / "src" / "pruefstand" / "schema")
FAELLE = sorted((KORPUS / "faelle").glob("*.yaml"))


def _fall(pfad: Path) -> dict:
    return yaml.safe_load(pfad.read_text(encoding="utf-8"))


def _validator(name: str) -> Draft202012Validator:
    s = json.loads((SCHEMA / f"{name}.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(s, format_checker=FormatChecker())


def _bauen_modul():
    spec = importlib.util.spec_from_file_location("bauen", KORPUS / "bauen.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def _record(fall: dict) -> dict:
    datei = next(d for d in fall["dateien"] if d["name"] == fall["eingabe"]["transkript"])
    return aus_claude_code(KORPUS / datei["pfad"], bytes.fromhex(fall["eingabe"]["salz_hex"]))


def test_genug_faelle():
    assert len(FAELLE) == 27


def test_korpus_profil_im_pruefstand_schema():
    fehler = list(_validator("korpus").iter_errors(_fall(KORPUS / "korpus.yaml")))
    assert not fehler, [f.message for f in fehler]


@pytest.mark.parametrize("pfad", FAELLE, ids=lambda p: p.stem)
def test_fall_im_pruefstand_schema(pfad):
    fall = _fall(pfad)
    fehler = list(_validator("fall").iter_errors(fall))
    assert not fehler, [f.message for f in fehler]
    profil = _fall(KORPUS / "korpus.yaml")
    assert not list(Draft202012Validator(profil["eingabe_schema"]).iter_errors(fall["eingabe"]))
    assert fall["id"] == f"steerbook-cc/2026/{pfad.stem}"
    for d in fall["dateien"]:
        assert hashlib.sha256((KORPUS / d["pfad"]).read_bytes()).hexdigest() == d["sha256"]


def test_bauen_reproduziert_den_korpus(tmp_path):
    for neu in _bauen_modul().bauen(tmp_path):
        alt = KORPUS / neu.relative_to(tmp_path)
        assert alt.read_bytes() == neu.read_bytes(), f"{alt} weicht vom Bauskript ab"
    assert len(list((tmp_path / "faelle").glob("*.yaml"))) == len(FAELLE)


@pytest.mark.parametrize("pfad", FAELLE, ids=lambda p: p.stem)
def test_extraktor_gegen_fall(pfad):
    fall = _fall(pfad)
    record = _record(fall)
    assert pruefe_record(record) == []
    assert abweichungen(record, fall["erwartet"]) == []


@pytest.mark.parametrize("pfad", FAELLE, ids=lambda p: p.stem)
def test_deterministisch(pfad):
    fall = _fall(pfad)
    assert json.dumps(_record(fall), sort_keys=True) == json.dumps(_record(fall), sort_keys=True)


def test_salz_aendert_nur_verweise():
    fall = _fall(FAELLE[1])
    datei = KORPUS / fall["dateien"][0]["pfad"]
    a = aus_claude_code(datei, b"\x00" * 32)
    b = aus_claude_code(datei, b"\x01" * 32)
    assert a["session_ref"] != b["session_ref"] and a["project_ref"] != b["project_ref"]
    for k in ("human", "agent", "outcome", "transcript", "started", "ended"):
        assert a[k] == b[k]


def test_kein_inhalt_im_nachweis():
    """Kein Text, kein Pfad, kein Dateiname, keine Sitzungs-ID aus dem Protokoll im Nachweis."""
    verboten = ["/home/beispiel", "projekt", "a.py", "seite.md", "Bitte", "rm -rf", "Block 1",
                "00000000-0000-4000-8000", "toolu_", "msg_", "main"]
    for pfad in FAELLE:
        text = json.dumps(_record(_fall(pfad)), ensure_ascii=False)
        for wort in verboten:
            assert wort not in text, f"{pfad.stem}: '{wort}' im Nachweis"


def test_kopie_gleich_dem_nachbarn():
    if not NACHBAR.exists():
        pytest.skip("Nachbarordner 01-pruefstand nicht vorhanden")
    def ohne_titel(pfad):
        # Der Titel trägt den Produktnamen und ist kein Teil des Vertrags.
        s = json.loads(pfad.read_text(encoding="utf-8"))
        s.pop("title", None)
        return s

    for name in ("fall", "korpus"):
        assert ohne_titel(SCHEMA / f"{name}.schema.json") == ohne_titel(
            NACHBAR / f"{name}.schema.json"
        ), f"Prüfstand-Schema {name} hat sich geändert: Kopie erneuern"
