# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Sitzungsnachweise prüfen: Schema und die Regeln, die JSON Schema nicht ausdrücken kann."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from functools import cache
from importlib import resources

from jsonschema import Draft202012Validator, FormatChecker

from .kanon import kanonisch, sha256_hex


@dataclass(frozen=True)
class Befund:
    ort: str
    text: str

    def __str__(self) -> str:
        return f"{self.ort}: {self.text}"


@cache
def schema(name: str) -> dict:
    text = resources.files("steerbook.schema").joinpath(f"{name}.schema.json").read_text("utf-8")
    return json.loads(text)


@cache
def _validator(name: str) -> Draft202012Validator:
    s = schema(name)
    Draft202012Validator.check_schema(s)
    return Draft202012Validator(s, format_checker=FormatChecker())


def _ort(pfad) -> str:
    return "/" + "/".join(str(p) for p in pfad) if pfad else "/"


def record_id(record: dict) -> str:
    """Die ID ist der Hash des Inhalts ohne `id` und `proof`: gleicher Inhalt, gleiche ID."""
    rumpf = {k: v for k, v in record.items() if k not in ("id", "proof")}
    return "urn:steerbook:record:" + sha256_hex(kanonisch(rumpf))[:32]


def _zeit(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def _steuerzeichen(wert, pfad: tuple = ()):
    """Kein Text im Nachweis darf Steuerzeichen enthalten. Das `$` des Python-Regex lässt einen
    Zeilenumbruch am Ende durch (ECMA-262 nicht); daraus würde ein zerrissener Trailer."""
    if isinstance(wert, str):
        if any(ord(c) < 32 or ord(c) == 127 for c in wert):
            yield Befund(_ort(pfad), "enthält Steuerzeichen")
    elif isinstance(wert, dict):
        for k, v in wert.items():
            yield from _steuerzeichen(v, (*pfad, k))
    elif isinstance(wert, list):
        for i, v in enumerate(wert):
            yield from _steuerzeichen(v, (*pfad, i))


def pruefe_record(record) -> list[Befund]:
    """Leere Liste = gültig. Zuerst Schema; nur wenn das stimmt, die inhaltlichen Regeln."""
    fehler = [
        Befund(_ort(f.absolute_path), f.message)
        for f in sorted(_validator("record").iter_errors(record), key=lambda f: list(f.path))
    ]
    if fehler:
        return fehler
    fehler = list(_steuerzeichen(record))
    if fehler:
        return fehler
    h, o = record["human"], record["outcome"]
    for feld in ("started", "ended"):  # das Muster prüft Ziffern, nicht, ob es den Tag gibt
        try:
            _zeit(record[feld])
        except ValueError:
            fehler.append(Befund(f"/{feld}", "kein gültiges Datum"))
    if fehler:
        return fehler
    if _zeit(record["ended"]) < _zeit(record["started"]):
        fehler.append(Befund("/ended", "liegt vor started"))
    dauer = (_zeit(record["ended"]) - _zeit(record["started"])).total_seconds()
    if record["active_seconds"] > dauer:
        fehler.append(Befund("/active_seconds", "größer als ended − started"))
    if h["interventions"] < h["interruptions"]:
        fehler.append(Befund("/human/interventions", "kleiner als interruptions"))
    if h["corrections"] > h["interruptions"] + h["rejections"]:
        fehler.append(Befund("/human/corrections", "größer als interruptions + rejections"))
    if h["corrections"] > h["prompts"]:
        fehler.append(Befund("/human/corrections", "größer als prompts"))
    if o["test_runs_ok"] > o["test_runs"]:
        fehler.append(Befund("/outcome/test_runs_ok", "größer als test_runs"))
    if record["id"] != record_id(record):
        fehler.append(Befund("/id", "passt nicht zum Inhalt (Hash ohne id und proof)"))
    return fehler
