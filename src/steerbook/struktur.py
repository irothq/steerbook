# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Formatdrift erkennen: welche Werte stehen in den Feldern, von denen die Zählung abhängt?

Gibt nur Zählungen und kurze Kennwerte aus (`^[A-Za-z0-9_.:-]{1,40}$`); alles andere erscheint
als «<anderer Wert>». Nie Text, Pfade oder Namen aus dem Protokoll.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from functools import cache
from importlib import resources
from pathlib import Path

KENNWERT = re.compile(r"^[A-Za-z0-9_.:-]{1,40}$")
ANDERER = "<anderer Wert>"


@cache
def bekannt() -> dict:
    text = resources.files("steerbook.regeln").joinpath("struktur-claude-code-v0.1.json")
    return json.loads(text.read_text("utf-8"))


def _kennwert(wert) -> str | None:
    if wert is None:
        return None
    if isinstance(wert, str) and KENNWERT.match(wert):
        return wert
    return ANDERER


def _felder(o: dict):
    """(Feld, Wert) für alle kritischen und beobachteten Felder eines Datensatzes."""
    typ = o.get("type")
    yield "type", typ
    if typ == "user":
        yield "user.turnOrigin", o.get("turnOrigin")
        if isinstance(o.get("origin"), dict):
            yield "user.origin.kind", o["origin"].get("kind")
        yield "user.toolDenialKind", o.get("toolDenialKind")
        if isinstance(o.get("permissionDecision"), dict):
            yield "user.permissionDecision.source", o["permissionDecision"].get("source")
            yield "user.permissionDecision.decision", o["permissionDecision"].get("decision")
    elif typ == "attachment" and isinstance(o.get("attachment"), dict):
        a = o["attachment"]
        yield "attachment.type", a.get("type")
        if a.get("type") == "queued_command" and isinstance(a.get("origin"), dict):
            yield "attachment.queued_command.origin.kind", a["origin"].get("kind")
    elif typ == "system":
        yield "system.subtype", o.get("subtype")


def zaehlen(pfade: list[Path]) -> dict:
    werte: dict[str, Counter] = defaultdict(Counter)
    dateien = zeilen = defekt = 0
    versionen: Counter = Counter()
    for pfad in pfade:
        dateien += 1
        with pfad.open("rb") as f:
            for roh in f:
                if not roh.strip():
                    continue
                zeilen += 1
                try:
                    o = json.loads(roh.removeprefix(b"\xef\xbb\xbf"))
                except (ValueError, RecursionError):
                    defekt += 1
                    continue
                if not isinstance(o, dict):
                    defekt += 1
                    continue
                if (v := _kennwert(o.get("version"))) and v != ANDERER:
                    versionen[v] += 1
                for feld, wert in _felder(o):
                    if (k := _kennwert(wert)) is not None:
                        werte[feld][k] += 1
    soll = bekannt()["kritisch"]
    unbekannt = {
        feld: {w: n for w, n in sorted(werte[feld].items()) if w not in liste}
        for feld, liste in soll.items()
    }
    unbekannt = {f: w for f, w in unbekannt.items() if w}
    return {
        "dateien": dateien, "zeilen": zeilen, "defekte_zeilen": defekt,
        "versionen": dict(sorted(versionen.items())),
        "kritisch_unbekannt": unbekannt,
        "werte": {f: dict(sorted(c.items())) for f, c in sorted(werte.items())},
    }
