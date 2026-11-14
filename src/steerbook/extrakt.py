# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Sitzungsnachweis aus einem Claude-Code-Protokoll (JSONL) gewinnen.

Gelesen wird zeilenweise; nichts aus dem Inhalt verlässt die Funktion außer Zählungen, Zeiten
und Hashes. Pfade, Dateinamen und Sitzungs-IDs gehen nur gesalzen (`verweis`) in den Nachweis.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from functools import cache
from importlib import resources
from pathlib import Path

from . import __version__
from .kanon import kanonisch, sha256_hex, verweis
from .validieren import record_id

REGELWERK = "extraktor-v0.1.json"
_KENNUNG = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
_VERSION = re.compile(r"^[0-9A-Za-z][0-9A-Za-z.+_-]{0,39}$")
_MODELL = re.compile(r"^[a-z0-9][a-z0-9.:@/_-]{0,79}$")
_FRUEHESTE = -62135596800   # 0001-01-01T00:00:00Z
_SPAETESTE = 253402300799   # 9999-12-31T23:59:59Z
LINIE_MAX = 64 * 1024 * 1024  # längere Zeilen zählen als defekt (Bilder in Protokollen: wenige MB)
ANDERE = ("peer", "task_notification", "scheduled", "system", "sdk", "unknown")


class ExtraktionsFehler(ValueError):
    pass


@cache
def regelwerk_text(name: str = REGELWERK) -> bytes:
    return resources.files("steerbook.regeln").joinpath(name).read_bytes()


@cache
def regelwerk(name: str = REGELWERK) -> dict:
    return json.loads(regelwerk_text(name))


def regelwerk_hash(name: str = REGELWERK) -> str:
    return sha256_hex(kanonisch(regelwerk(name)))


def _sekunden(text) -> int | None:
    if not isinstance(text, str):
        return None
    try:
        t = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=UTC)
    try:
        sek = int(t.timestamp())
    except (OverflowError, OSError, ValueError):
        return None
    # `fromisoformat` nimmt auch «9999-12-31T23:59:59-05:00» an; in UTC wäre das Jahr 10000.
    return sek if _FRUEHESTE <= sek <= _SPAETESTE else None


def _iso(sek: int) -> str:
    return datetime.fromtimestamp(sek, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# Typsichere Zugriffe: ein Protokoll ist fremde Eingabe. Was nicht den erwarteten Typ hat,
# zählt als «nicht da» — der Leser stürzt nie ab (tests/test_robust.py).
def _d(wert) -> dict:
    return wert if isinstance(wert, dict) else {}


def _s(wert) -> str | None:
    return wert if isinstance(wert, str) and wert else None


def _l(wert) -> list:
    return wert if isinstance(wert, list) else []


def _text(inhalt) -> str:
    if isinstance(inhalt, str):
        return inhalt
    return "".join(_s(b.get("text")) or "" for b in _l(inhalt)
                   if isinstance(b, dict) and b.get("type") == "text")


@dataclass
class _Stand:
    sitzung: str | None = None
    cwd: str | None = None
    version: str | None = None
    einstieg: str | None = None
    zeiten: list[int] = field(default_factory=list)
    modelle: set[str] = field(default_factory=set)
    zuege: set[str] = field(default_factory=set)
    aufrufe: set[str] = field(default_factory=set)
    dateien: set[str] = field(default_factory=set)
    unteragenten: int = 0
    tests: set[str] = field(default_factory=set)
    commits_ids: set[str] = field(default_factory=set)
    ergebnisse: set[str] = field(default_factory=set)
    abgelehnt: set[str] = field(default_factory=set)
    gesperrt: set[str] = field(default_factory=set)
    erlaubt: set[str] = field(default_factory=set)
    fremd_bearbeitet: set[str] = field(default_factory=set)
    h: dict = field(default_factory=lambda: dict.fromkeys(
        ("prompts", "interventions", "interruptions", "rejections", "approvals", "takeovers",
         "external_edits", "corrections"), 0))
    andere: dict = field(default_factory=lambda: dict.fromkeys(ANDERE, 0))
    o: dict = field(default_factory=lambda: dict.fromkeys(
        ("commits", "test_runs", "test_runs_ok"), 0))
    offene_korrektur: bool = False
    prompt_ohne_herkunft: bool = False


class _Leser:
    def __init__(self, regeln: dict):
        self.r = regeln
        self.s = _Stand()
        self.commit = re.compile(regeln["commit_muster"])
        self.test = re.compile(regeln["test_muster"])

    # -- Assistent ---------------------------------------------------------------------------
    def assistent(self, o: dict) -> None:
        m = _d(o.get("message"))
        modell = _s(m.get("model"))
        if modell in self.r["ohne_modell"]:
            return  # vom Programm erzeugte Meldung, kein Zug des Modells
        if modell and _MODELL.match(modell.lower()):
            self.s.modelle.add(modell.lower())
        zug = _s(m.get("id")) or _s(o.get("uuid"))
        if zug:
            self.s.zuege.add(zug)
        for b in _l(m.get("content")):
            if not isinstance(b, dict) or b.get("type") != "tool_use":
                continue
            tid, name, eingabe = _s(b.get("id")), _s(b.get("name")), _d(b.get("input"))
            if not tid or tid in self.s.aufrufe:
                continue
            self.s.aufrufe.add(tid)
            if name in self.r["schreibwerkzeuge"]:
                ziel = _s(eingabe.get("file_path")) or _s(eingabe.get("notebook_path"))
                if ziel:
                    self.s.dateien.add(ziel)
            elif name in self.r["unteragent_werkzeuge"]:
                self.s.unteragenten += 1
            elif name in self.r["shell_werkzeuge"]:
                befehl = _s(eingabe.get("command"))
                if befehl:
                    if self.test.search(befehl):
                        self.s.tests.add(tid)
                    if self.commit.search(befehl):
                        self.s.commits_ids.add(tid)

    # -- Nutzer ------------------------------------------------------------------------------
    def nutzer(self, o: dict) -> None:
        inhalt = _d(o.get("message")).get("content")
        ergebnisse = [b for b in _l(inhalt)
                      if isinstance(b, dict) and b.get("type") == "tool_result"]
        if ergebnisse:
            self._ergebnisse(o, ergebnisse)
            return
        if o.get("isSidechain") is True or o.get("isMeta") is True or (
                o.get("isCompactSummary") is True):
            return
        text = _text(inhalt)
        bild = any(isinstance(b, dict) and b.get("type") == "image" for b in _l(inhalt))
        if not text.strip() and not bild:
            return
        if text.startswith(self.r["unterbrechung_praefix"]):
            self.s.h["interruptions"] += 1
            self.s.h["interventions"] += 1
            self.s.offene_korrektur = True
            return
        herkunft = _s(o.get("turnOrigin")) or _s(_d(o.get("origin")).get("kind"))
        if herkunft is None:
            if text.lstrip().startswith("<"):
                return  # Befehls- und Systemmarken älterer Versionen
            self.s.prompt_ohne_herkunft = True
            herkunft = "human"
        art = self.r["herkunft"].get(herkunft, "unknown")
        if art == "human":
            self._mensch()
        else:
            self.s.andere[art] += 1

    def _mensch(self, mitten_im_zug: bool = False) -> None:
        self.s.h["prompts"] += 1
        if mitten_im_zug:
            self.s.h["interventions"] += 1
        if self.s.offene_korrektur:
            self.s.h["corrections"] += 1
            self.s.offene_korrektur = False

    def _ergebnisse(self, o: dict, ergebnisse: list[dict]) -> None:
        art = _s(o.get("toolDenialKind"))
        entscheidung = _d(o.get("permissionDecision"))
        mensch_entschied = _s(entscheidung.get("source")) in self.r["menschliche_quellen"]
        seitenstrang = o.get("isSidechain") is True
        for b in ergebnisse:
            tid = _s(b.get("tool_use_id"))
            if not tid or tid in self.s.ergebnisse:
                continue
            self.s.ergebnisse.add(tid)
            text = _text(b.get("content"))
            abgelehnt = (
                art in self.r["menschliche_ablehnung"]
                or text.startswith(self.r["ablehnung_praefix"])
                or (mensch_entschied and entscheidung.get("decision") == "reject")
            )
            if abgelehnt:
                if not seitenstrang:
                    self.s.abgelehnt.add(tid)
                    self.s.offene_korrektur = True
                continue
            if art in self.r["richtlinien_sperren"]:
                self.s.gesperrt.add(tid)
                continue
            if art in self.r["nicht_ausgefuehrt"]:
                continue  # abgebrochen: weder Ablehnung noch Ergebnis
            if mensch_entschied and entscheidung.get("decision") == "accept":
                self.s.erlaubt.add(tid)
            fehler = b.get("is_error") is True
            if tid in self.s.tests:
                self.s.o["test_runs"] += 1
                if not fehler:
                    self.s.o["test_runs_ok"] += 1
            if tid in self.s.commits_ids and not fehler:
                self.s.o["commits"] += 1
        if _d(o.get("toolUseResult")).get("userModified") is True and not seitenstrang:
            self.s.h["takeovers"] += 1

    # -- Anhänge -----------------------------------------------------------------------------
    def anhang(self, o: dict) -> None:
        if o.get("isSidechain") is True:
            return
        a = _d(o.get("attachment"))
        if a.get("type") == "queued_command":
            if _d(a.get("origin")).get("kind") == "human" or a.get("humanTurn") is True:
                self._mensch(mitten_im_zug=True)
        elif a.get("type") == "edited_text_file":
            name = _s(a.get("filename"))
            if name:
                self.s.fremd_bearbeitet.add(name)

    def zeile(self, o: dict) -> None:
        s = self.s
        s.sitzung = s.sitzung or _s(o.get("sessionId"))
        s.cwd = s.cwd or _s(o.get("cwd"))
        s.einstieg = s.einstieg or _s(o.get("entrypoint"))
        if _s(o.get("version")):
            s.version = o["version"]
        sek = _sekunden(o.get("timestamp"))
        if sek is not None:
            s.zeiten.append(sek)
        typ = o.get("type")
        if typ == "assistant":
            self.assistent(o)
        elif typ == "user":
            self.nutzer(o)
        elif typ == "attachment":
            self.anhang(o)


def _aktive_sekunden(zeiten: list[int], pause: int) -> int:
    z = sorted(zeiten)
    return sum(b - a for a, b in zip(z, z[1:], strict=False) if b - a <= pause)


def aus_claude_code(pfad, salz: bytes, domain: str | None = None,
                    regeln_name: str = REGELWERK) -> dict:
    """Sitzungsnachweis ohne `proof`. Gleiche Datei + gleiches Salz + gleiches Regelwerk ⇒
    byteweise gleicher Nachweis."""
    regeln = regelwerk(regeln_name)
    leser = _Leser(regeln)
    h = hashlib.sha256()
    zeilen = defekt = groesse = 0
    with Path(pfad).open("rb") as f:
        while roh := f.readline(LINIE_MAX + 1):
            h.update(roh)
            groesse += len(roh)
            if len(roh) > LINIE_MAX:
                # Riesige Zeile nicht in den Speicher laden: der Rest wird nur gehasht und gezählt.
                while not roh.endswith(b"\n") and (roh := f.readline(1 << 20)):
                    h.update(roh)
                    groesse += len(roh)
                zeilen += 1
                defekt += 1
                continue
            if zeilen == 0 and roh.startswith(b"\xef\xbb\xbf"):
                roh = roh[3:]  # BOM vor der ersten Zeile; der Hash rechnet über die Rohbytes
            if not roh.strip():
                continue
            zeilen += 1
            try:
                o = json.loads(roh)
            except (ValueError, RecursionError):  # JSON-, Unicode-Fehler, zu tief geschachtelt
                defekt += 1
                continue
            if isinstance(o, dict):
                leser.zeile(o)
            else:
                defekt += 1
    s = leser.s
    if not s.zeiten:
        raise ExtraktionsFehler("keine Zeitstempel: kein Claude-Code-Protokoll?")
    s.h["rejections"] = len(s.abgelehnt)
    s.h["approvals"] = len(s.erlaubt)
    s.h["external_edits"] = len(s.fremd_bearbeitet)
    heuristik = {"human.corrections", "human.external_edits", "outcome.commits",
                 "outcome.test_runs", "outcome.test_runs_ok"}
    if s.prompt_ohne_herkunft:
        heuristik.add("human.prompts")
    werkzeug = {"name": "claude-code", "version": "unbekannt"}
    if s.version and _VERSION.match(s.version):
        werkzeug["version"] = s.version
    if s.einstieg and _KENNUNG.match(s.einstieg):
        werkzeug["entrypoint"] = s.einstieg
    record = {
        "schema": "steerbook/record/v0.1",
        "id": "",
        "tool": werkzeug,
        "models": sorted(s.modelle)[:20],
        "session_ref": verweis(salz, "sitzung:" + (s.sitzung or Path(pfad).stem)),
        "project_ref": verweis(salz, "projekt:" + (s.cwd or "")),
        "started": _iso(min(s.zeiten)),
        "ended": _iso(max(s.zeiten)),
        "active_seconds": _aktive_sekunden(s.zeiten, regeln["pause_sekunden"]),
        "transcript": {
            "sha256": h.hexdigest(), "lines": zeilen, "bytes": groesse,
            "invalid_lines": defekt, "partial": False,
        },
        "human": s.h,
        "agent": {
            "turns": len(s.zuege),
            "tool_calls": len(s.aufrufe),
            "files_written": len(s.dateien),
            "policy_blocks": len(s.gesperrt),
            "subagent_calls": s.unteragenten,
        },
        "other_prompts": s.andere,
        "outcome": s.o,
        "extractor": {
            "name": "steerbook-extract",
            "version": __version__,
            "reader": regeln["reader"],
            "ruleset_sha256": regelwerk_hash(regeln_name),
        },
        "attestation": "self+reproducible",
        "heuristic": sorted(heuristik),
    }
    if domain:
        record["domain"] = domain
    record["id"] = record_id(record)
    return record
