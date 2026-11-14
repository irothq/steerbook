# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Gemeinsame Testhilfen."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from steerbook.validieren import record_id

WURZEL = Path(__file__).resolve().parents[1]
OB3_DATEI = WURZEL / "tests" / "daten" / "ob3" / "ob_v3p0_achievementcredential_schema.json"
OB3_SHA256 = "b7358e895f492e74055dc6bfc7ffc420d0e497f90c4579fb83d9519b86d393ea"


def ob3_schema() -> dict:
    """Offizielles OB-3.0-Schema von 1EdTech. Liegt nicht im Repository (Rechte bei 1EdTech),
    sondern wird einmal geholt, siehe `tests/daten/ob3/HERKUNFT.md`."""
    if not OB3_DATEI.exists():
        pytest.skip("OB-3.0-Schema fehlt: tests/daten/ob3/HERKUNFT.md")
    roh = OB3_DATEI.read_bytes()
    assert hashlib.sha256(roh).hexdigest() == OB3_SHA256, "OB-3.0-Schema weicht ab"
    return json.loads(roh)


def grund_record(**aenderungen) -> dict:
    """Gültiger Sitzungsnachweis als Ausgangspunkt; Änderungen als Pfad=Wert (`human__prompts`)."""
    r = {
        "schema": "steerbook/record/v0.1",
        "id": "",
        "tool": {"name": "claude-code", "version": "2.1.257", "entrypoint": "claude-desktop"},
        "models": ["claude-opus-5-5"],
        "session_ref": "0" * 32,
        "project_ref": "1" * 32,
        "started": "2026-11-06T09:00:00Z",
        "ended": "2026-11-06T10:00:00Z",
        "active_seconds": 1800,
        "transcript": {
            "sha256": "a" * 64, "lines": 120, "bytes": 50000, "invalid_lines": 0,
            "partial": False,
        },
        "human": {
            "prompts": 6, "interventions": 2, "interruptions": 1, "rejections": 1,
            "approvals": 0, "takeovers": 0, "external_edits": 0, "corrections": 2,
        },
        "agent": {
            "turns": 30, "tool_calls": 55, "files_written": 4, "policy_blocks": 0,
            "subagent_calls": 0,
        },
        "other_prompts": {
            "peer": 0, "task_notification": 0, "scheduled": 0, "system": 0, "sdk": 0,
            "unknown": 0,
        },
        "outcome": {"commits": 1, "test_runs": 3, "test_runs_ok": 2},
        "extractor": {
            "name": "steerbook-extract", "version": "0.1.0", "reader": "claude-code-jsonl/1",
            "ruleset_sha256": "b" * 64,
        },
        "attestation": "self+reproducible",
        "heuristic": ["human.corrections"],
    }
    for schluessel, wert in aenderungen.items():
        ziel = r
        teile = schluessel.split("__")
        for t in teile[:-1]:
            ziel = ziel[t]
        if wert is ENTFERNEN:
            del ziel[teile[-1]]
        else:
            ziel[teile[-1]] = copy.deepcopy(wert)
    r["id"] = record_id(r)
    return r


ENTFERNEN = object()
