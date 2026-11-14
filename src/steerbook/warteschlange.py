# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Hook `SessionEnd` und Abarbeitung der Warteschlange.

Der Hook schreibt nur eine Zeile (Pfad des Protokolls, Sitzung, Grund) und kehrt zurück; Claude
Code gibt SessionEnd-Hooks 1,5 s. Die Arbeit macht `abarbeiten`, im Hintergrund oder später.
Je Sitzung gibt es einen Nachweis (`records/<session_ref>.json`); ein fortgesetztes, längeres
Protokoll ersetzt den älteren Nachweis derselben Sitzung.
"""

from __future__ import annotations

import fcntl
import json
import os
import subprocess
import sys
import time
from pathlib import Path

WARTESCHLANGE = "warteschlange.jsonl"
IN_ARBEIT = "warteschlange.in-arbeit.jsonl"
FEHLER = "fehler.jsonl"


def einreihen(hook_eingabe: str, ort: Path) -> dict:
    """Aus der Hook-Eingabe (JSON von Claude Code) eine Zeile in die Warteschlange."""
    d = json.loads(hook_eingabe)
    if not isinstance(d, dict):
        raise ValueError("Hook-Eingabe ist kein JSON-Objekt")
    pfad = d.get("transcript_path")
    if not isinstance(pfad, str) or not pfad:
        raise ValueError("transcript_path fehlt")
    eintrag = {
        # Absolut, ab dem Ordner des Hooks: abgearbeitet wird später und anderswo.
        "transcript_path": os.path.abspath(os.path.expanduser(pfad)),
        "session_id": d.get("session_id"),
        "reason": d.get("reason"),
        "event": d.get("hook_event_name"),
        "eingereiht": int(time.time()),
    }
    ort.mkdir(parents=True, exist_ok=True, mode=0o700)
    zeile = (json.dumps(eintrag, ensure_ascii=False) + "\n").encode("utf-8")
    fd = os.open(ort / WARTESCHLANGE, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        os.write(fd, zeile)  # eine kurze Zeile mit O_APPEND: nicht verschränkt
    finally:
        os.close(fd)
    return eintrag


def im_hintergrund_abarbeiten(ort: Path) -> None:
    subprocess.Popen(
        [sys.executable, "-m", "steerbook.cli", "abarbeiten"],
        env={**os.environ, "STEERBOOK_HOME": str(ort)},
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def _fehler(ort: Path, eintrag: dict, grund: str) -> None:
    """Spur in `fehler.jsonl`: der Hintergrundlauf hat keine Ausgabe. Nur Grund und Sitzungs-ID,
    nie Inhalt. Lässt sich auch sie nicht schreiben, bleibt nur Schweigen."""
    try:
        with (ort / FEHLER).open("a", encoding="utf-8") as f:
            f.write(json.dumps({"zeit": int(time.time()), "grund": grund,
                                "session_id": eintrag.get("session_id")}) + "\n")
    except OSError:
        pass


def _ersetzt(alt: Path, neu: dict) -> bool:
    if not alt.exists():
        return True
    try:
        vorher = json.loads(alt.read_text(encoding="utf-8"))
        return neu["transcript"]["lines"] >= vorher["transcript"]["lines"]
    except (ValueError, KeyError, TypeError, OSError):
        return True  # beschädigter alter Nachweis: durch den neuen ersetzen


def _bearbeiten(ort: Path, in_arbeit: Path, wallet, signieren, stand: dict) -> None:
    from .extrakt import ExtraktionsFehler, aus_claude_code

    gesehen: set[str] = set()
    for zeile in in_arbeit.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            eintrag = json.loads(zeile)
            if not isinstance(eintrag, dict):
                raise ValueError
        except ValueError:
            _fehler(ort, {}, "zeile_unlesbar")
            stand["fehler"] += 1
            continue
        pfad = eintrag.get("transcript_path")
        if not isinstance(pfad, str) or not pfad or pfad in gesehen:
            continue
        gesehen.add(pfad)
        stand["verarbeitet"] += 1
        # Ein Eintrag, der nicht geht, darf die dahinter nicht aufhalten.
        try:
            record = aus_claude_code(pfad, wallet.salz)
            if signieren:
                record = signieren(record, wallet)
            ziel = ort / "records" / f"{record['session_ref']}.json"
            if _ersetzt(ziel, record):
                stand["ersetzt" if ziel.exists() else "neu"] += 1
                tmp = ziel.with_suffix(".tmp")
                tmp.write_text(json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True),
                               encoding="utf-8")
                os.replace(tmp, ziel)
        except FileNotFoundError:
            _fehler(ort, eintrag, "protokoll_fehlt")
            stand["fehler"] += 1
        except ExtraktionsFehler:
            _fehler(ort, eintrag, "kein_protokoll")
            stand["fehler"] += 1
        except OSError:
            _fehler(ort, eintrag, "nicht_lesbar")
            stand["fehler"] += 1
        except Exception as e:  # noqa: BLE001 — siehe oben
            _fehler(ort, eintrag, f"unerwartet:{type(e).__name__}")
            stand["fehler"] += 1


def abarbeiten(ort: Path, signieren=None) -> dict:
    """Arbeitet die Warteschlange ab. Ein zweiter Lauf zur selben Zeit tut nichts (Sperre).

    `signieren(record, wallet) -> record` setzt den Beweis; ohne sie bleibt er unsigniert.
    Gearbeitet wird, bis weder liegengebliebene noch neue Einträge da sind. Was nicht geht, steht
    in `fehler.jsonl`; eine unlesbare Wallet wird dort vermerkt und dann gemeldet.
    """
    from .wallet import Wallet

    ort.mkdir(parents=True, exist_ok=True, mode=0o700)
    stand = {"verarbeitet": 0, "neu": 0, "ersetzt": 0, "fehler": 0, "gesperrt": False}
    with (ort / ".sperre").open("w") as sperre:
        try:
            fcntl.flock(sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            stand["gesperrt"] = True
            return stand
        try:
            wallet = Wallet.oeffnen(ort)
        except (ValueError, OSError):
            _fehler(ort, {}, "wallet_unlesbar")
            raise
        (ort / "records").mkdir(exist_ok=True, mode=0o700)
        in_arbeit = ort / IN_ARBEIT
        while True:
            if not in_arbeit.exists():
                if not (ort / WARTESCHLANGE).exists():
                    break
                os.replace(ort / WARTESCHLANGE, in_arbeit)  # Hooks schreiben ab jetzt in eine neue
            _bearbeiten(ort, in_arbeit, wallet, signieren, stand)
            in_arbeit.unlink()
    return stand
