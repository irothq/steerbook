# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Hook `SessionEnd` in den Einstellungen von Claude Code ein- und austragen.

Die Einstellungsdatei ist die der Person (`~/.claude/settings.json`): es wird nur der eigene
Eintrag hinzugefügt oder entfernt, alles andere bleibt, wie es ist. Ohne `apply` wird nichts
geschrieben. Eine kaputte Datei wird nie überschrieben.
"""

from __future__ import annotations

import copy
import json
import os
import shlex
import sys
from pathlib import Path

EREIGNIS = "SessionEnd"
ZEITLIMIT = 5
SICHERUNG = ".steerbook-sicherung"
KENNZEICHEN = "hook-sessionend"


class EinstellungenFehler(ValueError):
    pass


def standard_pfad() -> Path:
    return Path.home() / ".claude" / "settings.json"


def steerbook_befehl() -> str:
    """Aufruf zu diesem Interpreter: das Skript `steerbook` daneben, sonst `-m steerbook.cli`."""
    exe = Path(sys.executable).parent / "steerbook"
    if exe.is_file():
        return shlex.quote(str(exe))
    return f"{shlex.quote(sys.executable)} -m steerbook.cli"


def standard_befehl() -> str:
    return f"{steerbook_befehl()} {KENNZEICHEN}"


def lesen(pfad: Path) -> dict:
    """Die Einstellungen, oder `{}` ohne Datei. Prüft nur, was angefasst wird."""
    if not pfad.exists():
        return {}
    try:
        einst = json.loads(pfad.read_text(encoding="utf-8"))
    except ValueError as e:
        raise EinstellungenFehler(f"{pfad}: keine gültige JSON-Datei ({e})") from None
    if not isinstance(einst, dict):
        raise EinstellungenFehler(f"{pfad}: kein JSON-Objekt")
    haken = einst.get("hooks")
    if haken is not None:
        if not isinstance(haken, dict):
            raise EinstellungenFehler(f"{pfad}: «hooks» ist kein Objekt")
        gruppen = haken.get(EREIGNIS)
        if gruppen is not None:
            if not isinstance(gruppen, list):
                raise EinstellungenFehler(f"{pfad}: «hooks.{EREIGNIS}» ist keine Liste")
            for g in gruppen:
                if not isinstance(g, dict) or not isinstance(g.get("hooks", []), list):
                    raise EinstellungenFehler(f"{pfad}: «hooks.{EREIGNIS}» hat einen Eintrag, "
                                              f"den ich nicht verstehe")
    return einst


def _unser(eintrag) -> bool:
    befehl = eintrag.get("command") if isinstance(eintrag, dict) else None
    return isinstance(befehl, str) and KENNZEICHEN in befehl and "steerbook" in befehl


def _gruppen(einst: dict) -> list[dict]:
    return einst.get("hooks", {}).get(EREIGNIS, [])


def eingerichtet(einst: dict) -> bool:
    return any(_unser(h) for g in _gruppen(einst) for h in g.get("hooks", []))


def eintrag(befehl: str) -> dict:
    return {"hooks": [{"type": "command", "command": befehl, "timeout": ZEITLIMIT}]}


def einrichten(einst: dict, befehl: str) -> dict:
    """Neue Einstellungen mit dem Hook (die übergebenen bleiben unverändert)."""
    neu = copy.deepcopy(einst)
    if not eingerichtet(neu):
        neu.setdefault("hooks", {}).setdefault(EREIGNIS, []).append(eintrag(befehl))
    return neu


def entfernen(einst: dict) -> tuple[dict, int]:
    """Neue Einstellungen ohne den eigenen Hook und die Zahl der entfernten Einträge. Behälter, die
    dadurch leer werden, verschwinden; alles andere bleibt."""
    neu = copy.deepcopy(einst)
    entfernt = 0
    if eingerichtet(neu):
        behalten = []
        for g in _gruppen(neu):
            drin = g.get("hooks", [])
            rest = [h for h in drin if not _unser(h)]
            entfernt += len(drin) - len(rest)
            if rest or len(rest) == len(drin):
                behalten.append({**g, "hooks": rest} if len(rest) != len(drin) else g)
        if behalten:
            neu["hooks"][EREIGNIS] = behalten
        else:
            del neu["hooks"][EREIGNIS]
            if not neu["hooks"]:
                del neu["hooks"]
    return neu, entfernt


def schreiben(pfad: Path, einst: dict) -> Path | None:
    """Schreibt atomar; die bisherige Datei bleibt als `<datei>.steerbook-sicherung` (→ Pfad)."""
    sicherung = None
    pfad.parent.mkdir(parents=True, exist_ok=True)
    modus = None
    if pfad.exists():
        sicherung = pfad.with_name(pfad.name + SICHERUNG)
        sicherung.write_bytes(pfad.read_bytes())
        modus = pfad.stat().st_mode & 0o777
    tmp = pfad.with_name(pfad.name + ".steerbook-neu")
    tmp.write_text(json.dumps(einst, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if modus is not None:
        os.chmod(tmp, modus)
    os.replace(tmp, pfad)
    return sicherung
