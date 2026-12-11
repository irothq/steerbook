# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Überblick über den Ordner der Person: kommt etwas an, und geht etwas schief?

Nur lesen: legt weder Wallet noch Ordner an. Aus dem Hintergrundlauf gibt es sonst keine Ausgabe;
dieser Befehl macht seine Spur (`fehler.jsonl`) sichtbar.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .warteschlange import FEHLER, IN_ARBEIT, WARTESCHLANGE


def _zeilen(pfad: Path) -> list[str]:
    try:
        return [z for z in pfad.read_text(encoding="utf-8", errors="replace").splitlines()
                if z.strip()]
    except OSError:
        return []


def _hook() -> bool | None:
    """Ist der Hook in den Einstellungen von Claude Code eingetragen? None: Datei nicht lesbar."""
    from . import haken

    try:
        return haken.eingerichtet(haken.lesen(haken.standard_pfad()))
    except (ValueError, OSError):
        return None


def uebersicht(ort: Path) -> dict:
    from .wallet import DATEI, Wallet

    wallet, wallet_fehler = None, None
    if (ort / DATEI).exists():
        try:
            wallet = Wallet.laden(ort).did
        except (ValueError, OSError) as e:
            wallet_fehler = str(e)
    nachweise = signiert = unlesbar = 0
    letzter = None
    for pfad in sorted((ort / "records").glob("*.json")):
        try:
            r = json.loads(pfad.read_text(encoding="utf-8"))
            beginn = r["started"][:10]
            gesehen_signiert = bool(r.get("proof"))
        except (OSError, ValueError, KeyError, TypeError):
            unlesbar += 1
            continue
        nachweise += 1
        signiert += gesehen_signiert
        letzter = max(letzter or beginn, beginn)
    gruende: Counter = Counter()
    for zeile in _zeilen(ort / FEHLER):
        try:
            gruende[str(json.loads(zeile).get("grund", "?"))] += 1
        except (ValueError, AttributeError):
            gruende["?"] += 1
    s = {
        "ort": str(ort), "wallet": wallet, "nachweise": nachweise, "signiert": signiert,
        "unlesbar": unlesbar, "letzter_beginn": letzter,
        "wartend": len(_zeilen(ort / WARTESCHLANGE)), "in_arbeit": len(_zeilen(ort / IN_ARBEIT)),
        "fehler": dict(sorted(gruende.items())),
        "hook": _hook(),
    }
    if wallet_fehler:
        s["wallet_fehler"] = wallet_fehler
    return s


def _hook_text(hook: bool | None) -> str:
    if hook is None:
        return "unbekannt (Einstellungen von Claude Code nicht lesbar)"
    return "eingerichtet" if hook else "nicht eingerichtet (`steerbook hook-install`)"


def als_text(s: dict) -> str:
    wallet = s["wallet"] or s.get("wallet_fehler") or (
        "noch keine (wird beim ersten Befehl angelegt, der sie braucht)")
    fehler = ", ".join(f"{g}: {n}" for g, n in s["fehler"].items()) or "keine"
    zeilen = [
        f"Ordner:            {s['ort']}",
        f"Wallet:            {wallet}",
        f"Sitzungsnachweise: {s['nachweise']} (davon signiert: {s['signiert']})"
        + (f", unlesbar: {s['unlesbar']}" if s["unlesbar"] else ""),
        f"Letzter Beginn:    {s['letzter_beginn'] or '-'}",
        f"Hook:              {_hook_text(s['hook'])}",
        f"Warteschlange:     {s['wartend']} wartend, {s['in_arbeit']} in Arbeit",
        f"Fehler:            {fehler}",
    ]
    if s["fehler"]:
        zeilen.append(f"                   Einzelheiten (ohne Inhalt): {s['ort']}/{FEHLER}")
    if s["wartend"]:
        zeilen.append("                   Wartende Einträge: `steerbook abarbeiten`")
    return "\n".join(zeilen)
