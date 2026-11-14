# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 1: Schema des Sitzungsnachweises. 10 gültige, 10 ungültige, jeder an seinem Feld."""

from __future__ import annotations

import pytest
from hilfen import ENTFERNEN, grund_record
from jsonschema import Draft202012Validator

from steerbook.validieren import pruefe_record, record_id, schema

GUELTIG = {
    "grund": {},
    "ohne_entrypoint": {"tool__entrypoint": ENTFERNEN},
    "mit_domain": {
        "domain": "http://data.europa.eu/esco/occupation/f2b15a0e-e65a-438a-affb-29b9d50b77d1"
    },
    "zwei_modelle": {"models": ["claude-opus-5-5", "claude-fable-5-1"]},
    "ohne_modell": {"models": []},
    "nullsitzung": {
        "active_seconds": 0, "ended": "2026-11-06T09:00:00Z",
        "human": {k: 0 for k in grund_record()["human"]},
        "outcome": {"commits": 0, "test_runs": 0, "test_runs_ok": 0},
    },
    "teilweise": {"transcript__partial": True, "transcript__invalid_lines": 3},
    "mehrere_heuristiken": {
        "heuristic": ["human.external_edits", "human.corrections", "outcome.commits"]
    },
    "fremde_anstoesse": {"other_prompts__peer": 12, "other_prompts__task_notification": 3},
    "mit_beweis": {"proof": {
        "type": "steerbook/jws-detached/v1", "kid": "did:jwk:eyJrdHkiOiJSU0EifQ#0",
        "jws": "eyJhbGciOiJSUzI1NiJ9..c2lnbmF0dXI",
    }},
}

# Name → (Änderung, Ort, an dem der Fehler gemeldet werden muss)
UNGUELTIG = {
    "falsches_schema": ({"schema": "steerbook/record/v9"}, "/schema"),
    "freitext_feld": ({"human__notiz": "hat gut gearbeitet"}, "/human"),
    "pfad_statt_verweis": ({"project_ref": "/home/x/projekt/geheim"}, "/project_ref"),
    "negative_zahl": ({"human__rejections": -1}, "/human/rejections"),
    "kommazahl": ({"agent__turns": 2.5}, "/agent/turns"),
    "zeit_ohne_z": ({"started": "2026-11-06T09:00:00+01:00"}, "/started"),
    "ende_vor_beginn": ({"ended": "2026-11-06T08:00:00Z", "active_seconds": 0}, "/ended"),
    "aktiv_zu_lang": ({"active_seconds": 3601}, "/active_seconds"),
    "korrektur_ohne_anlass": (
        {"human__corrections": 3, "human__interruptions": 1, "human__rejections": 1},
        "/human/corrections",
    ),
    "tests_ok_mehr_als_tests": ({"outcome__test_runs_ok": 4}, "/outcome/test_runs_ok"),
}


def test_schema_selbst_gueltig():
    Draft202012Validator.check_schema(schema("record"))


@pytest.mark.parametrize("name", sorted(GUELTIG))
def test_gueltig(name):
    befunde = pruefe_record(grund_record(**GUELTIG[name]))
    assert befunde == [], [str(b) for b in befunde]


@pytest.mark.parametrize("name", sorted(UNGUELTIG))
def test_ungueltig_am_richtigen_feld(name):
    aenderung, ort = UNGUELTIG[name]
    befunde = pruefe_record(grund_record(**aenderung))
    assert befunde, f"{name}: hätte scheitern müssen"
    assert any(b.ort == ort for b in befunde), [str(b) for b in befunde]


def test_id_haengt_am_inhalt():
    r = grund_record()
    r["human"]["prompts"] += 1
    assert any(b.ort == "/id" for b in pruefe_record(r))
    r["id"] = record_id(r)
    assert pruefe_record(r) == []


def test_id_ignoriert_beweis():
    ohne = grund_record()
    mit = grund_record(**GUELTIG["mit_beweis"])
    assert ohne["id"] == mit["id"]
