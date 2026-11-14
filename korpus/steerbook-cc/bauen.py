# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Baut den Korpus `steerbook-cc`: synthetische Claude-Code-Protokolle + Prüfstand-Fälle.

Die Protokolle folgen den Feldnamen, die in echten Claude-Code-Protokollen (2.1.x) gezählt wurden
(nur Struktur, kein Inhalt; 06.11.2026). Die Erwartungswerte stehen hier von Hand je Szenario und
kommen nie aus dem Extraktor.

    python korpus/steerbook-cc/bauen.py [zielordner]
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import yaml

HIER = Path(__file__).resolve().parent
SALZ_HEX = "00" * 32
QUELLE = (
    "synthetisch; Feldnamen nach Struktur-Zählung echter Claude-Code-Protokolle 2.1.x "
    "(nur Typen und Schlüssel, 06.11.2026)"
)


class Protokoll:
    def __init__(self, nr: int, version: str = "2.1.257", mit_herkunft: bool = True):
        self.sitzung = f"00000000-0000-4000-8000-{nr:012d}"
        self.version = version
        self.mit_herkunft = mit_herkunft
        self.t = datetime(2026, 11, 6, 9, 0, 0, tzinfo=UTC)
        self.n = 0
        self.zeilen: list[bytes] = []
        self.letzte_uuid: str | None = None

    def warte(self, sekunden: int) -> Protokoll:
        self.t += timedelta(seconds=sekunden)
        return self

    def _basis(self, typ: str, **felder) -> dict:
        self.n += 1
        uuid = f"{self.sitzung[:8]}-0000-4000-9000-{self.n:012d}"
        d = {
            "parentUuid": self.letzte_uuid, "isSidechain": False, "userType": "external",
            "cwd": "/home/beispiel/projekt", "sessionId": self.sitzung, "version": self.version,
            "gitBranch": "main", "entrypoint": "claude-desktop", "type": typ, "uuid": uuid,
            "timestamp": self.t.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        }
        d.update(felder)
        self.letzte_uuid = uuid
        return d

    def _schreibe(self, d: dict) -> None:
        zeile = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
        self.zeilen.append(zeile.encode() + b"\n")
        self.warte(5)

    def mensch(self, text: str = "Bitte weiter.", herkunft: str | None = "human", **felder):
        if self.mit_herkunft and herkunft is not None:
            felder.setdefault("turnOrigin", herkunft)
            felder.setdefault("permissionMode", "auto")
        self._schreibe(self._basis("user", message={"role": "user", "content": text}, **felder))
        return self

    def assistent(self, text: str = "Erledigt.", modell: str = "claude-opus-5-5",
                  msg_id: str | None = None, **felder):
        m = {"id": msg_id or f"msg_{self.n + 1:04d}", "type": "message", "role": "assistant",
             "model": modell, "content": [{"type": "text", "text": text}]}
        self._schreibe(self._basis("assistant", message=m, **felder))
        return self

    def werkzeug(self, name: str, eingabe: dict, modell: str = "claude-opus-5-5",
                 msg_id: str | None = None, **felder) -> str:
        tid = f"toolu_{self.sitzung[-4:]}{self.n + 1:04d}"
        m = {"id": msg_id or f"msg_{self.n + 1:04d}", "type": "message", "role": "assistant",
             "model": modell,
             "content": [{"type": "tool_use", "id": tid, "name": name, "input": eingabe}]}
        self._schreibe(self._basis("assistant", message=m, **felder))
        return tid

    def ergebnis(self, tid: str, text: str = "ok", fehler: bool = False, **felder):
        block = {"tool_use_id": tid, "type": "tool_result", "content": text}
        if fehler:
            block["is_error"] = True
        felder.setdefault("toolUseResult", {"stdout": "", "stderr": "", "interrupted": False})
        felder.setdefault("sourceToolUseID", tid)
        self._schreibe(self._basis("user", message={"role": "user", "content": [block]}, **felder))
        return self

    def ergebnisse(self, bloecke: list[dict], **felder):
        """Mehrere tool_result-Blöcke in einem Datensatz (parallele Aufrufe)."""
        felder.setdefault("toolUseResult", {"stdout": "", "stderr": "", "interrupted": False})
        self._schreibe(self._basis("user", message={"role": "user", "content": bloecke}, **felder))
        return self

    def mensch_bild(self, text: str | None = None):
        inhalt = [{"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                "data": "iVBORw0KGgo="}}]
        if text:
            inhalt.append({"type": "text", "text": text})
        self._schreibe(self._basis("user", message={"role": "user", "content": inhalt},
                                   turnOrigin="human", permissionMode="auto"))
        return self

    def anhang(self, anhang: dict):
        self._schreibe(self._basis("attachment", attachment=anhang))
        return self

    def roh(self, daten: bytes):
        self.zeilen.append(daten)
        return self

    def bytes(self) -> bytes:
        return b"".join(self.zeilen)


ABGELEHNT = (
    "The user doesn't want to proceed with this tool use. The tool use was rejected "
    "(eg. if it was a file edit, the new_string was NOT written to the file). STOP what you are "
    "doing and wait for the user to tell you how to proceed."
)
NULL_H = dict.fromkeys(("prompts", "interventions", "interruptions", "rejections", "approvals",
                        "takeovers", "external_edits", "corrections"), 0)
NULL_O = {"commits": 0, "test_runs": 0, "test_runs_ok": 0}
# Ohne turnOrigin zählt ein Auftrag nur heuristisch; dann steht human.prompts mit in der Liste.
HEURISTIK_MIT_PROMPTS = ["human.corrections", "human.external_edits", "human.prompts",
                         "outcome.commits", "outcome.test_runs", "outcome.test_runs_ok"]


def _bash(p: Protokoll, befehl: str) -> str:
    return p.werkzeug("Bash", {"command": befehl, "description": "Befehl"})


# Jedes Szenario: (Titel, Beschreibung, Tags, Protokoll, erwartete Werte als Pfad → Wert)
def s_minimal():
    p = Protokoll(1).mensch("Schreib eine Zeile.").assistent()
    return ("Minimale Sitzung", "Ein Auftrag, eine Antwort.", ["grundfall"], p,
            {"human": {**NULL_H, "prompts": 1}, "agent.turns": 1, "agent.tool_calls": 0,
             "outcome": NULL_O, "models": ["claude-opus-5-5"], "active_seconds": 5,
             "started": "2026-11-06T09:00:00Z", "ended": "2026-11-06T09:00:05Z"})


def s_ablehnung():
    p = Protokoll(2).mensch("Räum auf.")
    t = _bash(p, "rm -rf build")
    p.ergebnis(t, ABGELEHNT, fehler=True, toolDenialKind="user-rejected",
               toolUseResult="User rejected tool use")
    p.mensch("Nicht löschen, nur auflisten.")
    t2 = _bash(p, "ls build")
    p.ergebnis(t2, "a\nb").assistent()
    return ("Ablehnung durch die Person, danach neuer Auftrag",
            "Werkzeugaufruf abgelehnt (toolDenialKind user-rejected); der folgende Auftrag ist "
            "eine Korrektur.", ["ablehnung", "korrektur"], p,
            {"human": {**NULL_H, "prompts": 2, "rejections": 1, "corrections": 1},
             "agent.tool_calls": 2, "agent.turns": 3})


def s_ablehnung_alt():
    p = Protokoll(3, version="2.0.14", mit_herkunft=False).mensch("Ändere die Datei.")
    t = p.werkzeug("Edit", {"file_path": "/home/beispiel/projekt/a.py", "old_string": "x",
                            "new_string": "y"})
    p.ergebnis(t, ABGELEHNT, fehler=True, toolUseResult="User rejected tool use")
    p.assistent("Verstanden.")
    return ("Ablehnung in älterer Version (nur Text, kein toolDenialKind)",
            "Ohne turnOrigin; Auftrag zählt heuristisch. Abgelehnter Edit schreibt keine Datei, "
            "zählt aber als geplanter Schreibzugriff.", ["ablehnung", "alte-version"], p,
            {"human": {**NULL_H, "prompts": 1, "rejections": 1}, "tool.version": "2.0.14",
             "agent.files_written": 1, "heuristic": HEURISTIK_MIT_PROMPTS})


def s_unterbrechung():
    p = Protokoll(4).mensch("Bau das Modul.")
    t = _bash(p, "python -m build")
    p.ergebnis(t, "läuft")
    p.mensch("[Request interrupted by user]", herkunft=None)
    p.mensch("Zuerst die Tests.")
    t2 = _bash(p, "python -m pytest -q")
    p.ergebnis(t2, "3 passed").assistent()
    return ("Unterbrechung und Korrektur",
            "Die Person unterbricht; der nächste Auftrag ist eine Korrektur. Ein Testlauf grün.",
            ["unterbrechung", "korrektur", "tests"], p,
            {"human": {**NULL_H, "prompts": 2, "interventions": 1, "interruptions": 1,
                       "corrections": 1},
             "outcome": {"commits": 0, "test_runs": 1, "test_runs_ok": 1}})


def s_mitten_im_zug():
    p = Protokoll(5).mensch("Übersetze die Seite.")
    t = p.werkzeug("Read", {"file_path": "/home/beispiel/projekt/seite.md"})
    p.ergebnis(t, "Inhalt")
    p.anhang({"type": "queued_command", "prompt": "Bitte Sie statt du.", "commandMode": "prompt",
              "humanTurn": True, "origin": {"kind": "human"}})
    p.anhang({"type": "queued_command", "prompt": "Nachricht einer anderen Sitzung",
              "commandMode": "prompt", "origin": {"kind": "peer", "from": "sitzung-b"}})
    p.assistent()
    return ("Nachricht der Person mitten im Zug",
            "queued_command mit humanTurn/origin human zählt als Auftrag und Eingriff; die einer "
            "anderen Sitzung nicht.", ["eingriff"], p,
            {"human": {**NULL_H, "prompts": 2, "interventions": 1}, "other_prompts.peer": 0})


def s_genehmigung():
    p = Protokoll(6).mensch("Installiere die Abhängigkeit.")
    t = _bash(p, "pip install requests")
    p.ergebnis(t, "ok", permissionDecision={"decision": "accept", "source": "user_temporary"})
    t2 = _bash(p, "ls")
    p.ergebnis(t2, "ok", permissionDecision={"decision": "accept", "source": "config",
                                             "reasonType": "mode"})
    t3 = _bash(p, "git push")
    p.ergebnis(t3, "abgelehnt", fehler=True,
               permissionDecision={"decision": "reject", "source": "user_permanent"})
    p.assistent()
    return ("Genehmigungen: von der Person und aus der Konfiguration",
            "Nur Entscheidungen mit Quelle user_* zählen; config zählt nicht. Ablehnung über "
            "permissionDecision.", ["genehmigung", "ablehnung"], p,
            {"human": {**NULL_H, "prompts": 1, "approvals": 1, "rejections": 1},
             "agent.tool_calls": 3})


def s_uebernahme():
    p = Protokoll(7).mensch("Passe den Text an.")
    t = p.werkzeug("Edit", {"file_path": "/home/beispiel/projekt/b.md", "old_string": "a",
                            "new_string": "b"})
    p.ergebnis(t, "geändert", toolUseResult={"filePath": "/home/beispiel/projekt/b.md",
                                             "userModified": True})
    t2 = p.werkzeug("Edit", {"file_path": "/home/beispiel/projekt/b.md", "old_string": "c",
                             "new_string": "d"})
    p.ergebnis(t2, "geändert", toolUseResult={"filePath": "/home/beispiel/projekt/b.md",
                                              "userModified": False})
    p.assistent()
    return ("Übernahme: Person ändert den Vorschlag vor dem Annehmen",
            "toolUseResult.userModified true zählt einmal; false nicht.", ["uebernahme"], p,
            {"human": {**NULL_H, "prompts": 1, "takeovers": 1}, "agent.files_written": 1})


def s_fremd_bearbeitet():
    p = Protokoll(8).mensch("Lies die Notizen.")
    p.anhang({"type": "edited_text_file", "filename": "/home/beispiel/projekt/n.md",
              "snippet": "…"})
    p.anhang({"type": "edited_text_file", "filename": "/home/beispiel/projekt/n.md",
              "snippet": "…"})
    p.anhang({"type": "edited_text_file", "filename": "/home/beispiel/projekt/m.md",
              "snippet": "…"})
    p.assistent()
    return ("Dateien außerhalb des Agenten geändert",
            "edited_text_file zählt je Datei einmal (heuristisch: Person, Formatierer oder andere "
            "Sitzung).", ["extern"], p,
            {"human": {**NULL_H, "prompts": 1, "external_edits": 2}})


def s_richtlinie():
    p = Protokoll(9).mensch("Spiel es aus.")
    t = _bash(p, "./deploy.sh prod")
    p.ergebnis(t, "Permission for this action has been denied.", fehler=True,
               toolDenialKind="automode-blocked")
    p.mensch("Gut, dann nicht.")
    p.assistent()
    return ("Sperre durch Richtlinie ist keine Ablehnung der Person",
            "automode-blocked zählt als policy_blocks; der nächste Auftrag ist keine Korrektur.",
            ["richtlinie"], p,
            {"human": {**NULL_H, "prompts": 2}, "agent.policy_blocks": 1})


def s_tests_und_commits():
    p = Protokoll(10).mensch("Mach es fertig.")
    for befehl, text, fehler in (
        ("cd /home/beispiel/projekt && python -m pytest -q", "5 passed", False),
        ("pytest tests/test_a.py", "1 failed", True),
        ("npm run test", "ok", False),
        ("pytester --help", "kein Test", False),
        ('git commit -m "Block 1"', "[main abc] Block 1", False),
        ('git -C /home/beispiel/projekt commit -q -m "Block 2"', "", False),
        ('git commit -m "kaputt"', "nothing to commit", True),
        ("git log --oneline -1 # commit", "abc", False),
    ):
        p.ergebnis(_bash(p, befehl), text, fehler=fehler)
    p.assistent()
    return ("Testläufe und Commits",
            "Drei Testläufe (zwei grün), zwei erfolgreiche Commits; 'pytester' und 'git log' "
            "zählen nicht, ein gescheiterter Commit auch nicht.", ["tests", "commits"], p,
            {"outcome": {"commits": 2, "test_runs": 3, "test_runs_ok": 2},
             "agent.tool_calls": 8})


def s_herkunft():
    p = Protokoll(11).mensch("Fang an.")
    p.mensch("Nachricht A", herkunft="peer").mensch("Nachricht B", herkunft="peer")
    p.mensch("Aufgabe fertig", herkunft="task_notification")
    p.mensch("Weckruf", herkunft="scheduled").mensch("SDK", herkunft="sdk")
    p.mensch("Neu", herkunft="irgendwas")
    p.mensch("Eingabe ohne turnOrigin", herkunft=None,
             origin={"kind": "task-notification", "senderTaskId": "t1"})
    p.assistent()
    return ("Herkunft der Anstöße",
            "Nur turnOrigin human zählt als Auftrag der Person; andere Herkünfte getrennt, "
            "unbekannte als unknown; origin.kind ersetzt fehlendes turnOrigin.", ["herkunft"], p,
            {"human": {**NULL_H, "prompts": 1},
             "other_prompts": {"peer": 2, "task_notification": 2, "scheduled": 1, "system": 0,
                               "sdk": 1, "unknown": 1}})


def s_meta_und_marken():
    p = Protokoll(12, version="2.0.14", mit_herkunft=False)
    p.mensch("<command-name>/model</command-name>")
    p.mensch("Hinweis des Systems", isMeta=True)
    p.mensch("Zusammenfassung", isCompactSummary=True)
    p.mensch("Echter Auftrag ohne Herkunftsfeld")
    p.mensch("   ")
    p.assistent()
    return ("Systemeinträge zählen nicht",
            "isMeta, isCompactSummary, Marken '<…>' und leere Eingaben zählen nicht; ein Auftrag "
            "ohne turnOrigin zählt heuristisch.", ["meta", "alte-version"], p,
            {"human": {**NULL_H, "prompts": 1}, "heuristic": HEURISTIK_MIT_PROMPTS})


def s_zeiten():
    p = Protokoll(13).mensch("Erster Teil.")      # 09:00:00
    p.warte(55).assistent()                        # 09:01:00
    p.warte(1195).mensch("Nach der Pause.")        # 09:21:00 (Lücke 1200 s > 600 s)
    p.warte(595).assistent()                       # 09:31:00 (Lücke 600 s, zählt noch)
    return ("Aktive Zeit ohne Pausen über 10 Minuten",
            "Lücken bis 600 s zählen, größere nicht: 60 + 600 = 660 s aktiv.", ["zeit"], p,
            {"active_seconds": 660, "started": "2026-11-06T09:00:00Z",
             "ended": "2026-11-06T09:31:00Z"})


def s_unteragent_und_schreiben():
    p = Protokoll(14).mensch("Teile die Arbeit auf.")
    for name, eingabe in (
        ("Task", {"description": "Suche", "prompt": "…"}),
        ("Agent", {"description": "Prüfe", "prompt": "…"}),
        ("Write", {"file_path": "/home/beispiel/projekt/a.py", "content": "x"}),
        ("Edit", {"file_path": "/home/beispiel/projekt/a.py", "old_string": "x",
                  "new_string": "y"}),
        ("Edit", {"file_path": "/home/beispiel/projekt/b.py", "old_string": "x",
                  "new_string": "y"}),
        ("NotebookEdit", {"notebook_path": "/home/beispiel/projekt/c.ipynb", "new_source": "1"}),
    ):
        p.ergebnis(p.werkzeug(name, eingabe), "ok")
    t = p.werkzeug("Bash", {"command": "pytest"}, isSidechain=True)
    p.ergebnis(t, "2 passed", isSidechain=True)
    p.mensch("Auftrag an den Unteragenten", isSidechain=True)
    p.assistent()
    return ("Unteragenten und geschriebene Dateien",
            "Task und Agent zählen als Unteragent; drei verschiedene Dateien; Werkzeuge im "
            "Seitenstrang zählen zum Agenten, ein Auftrag im Seitenstrang nicht zur Person.",
            ["unteragent", "dateien"], p,
            {"human": {**NULL_H, "prompts": 1}, "agent.subagent_calls": 2,
             "agent.files_written": 3, "agent.tool_calls": 7,
             "outcome": {"commits": 0, "test_runs": 1, "test_runs_ok": 1}})


def s_modelle():
    p = Protokoll(15).mensch("Los.")
    p.assistent("Teil 1", msg_id="msg_A")
    p.werkzeug("Read", {"file_path": "/x"}, msg_id="msg_A")
    p.assistent("Teil 2", modell="claude-fable-5-1", msg_id="msg_B")
    p.assistent("Systemmeldung", modell="<synthetic>", msg_id="msg_C")
    return ("Modelle und Züge",
            "Datensätze mit gleicher message.id sind ein Zug; '<synthetic>' ist weder Modell "
            "noch Zug.", ["modelle"], p,
            {"models": ["claude-fable-5-1", "claude-opus-5-5"], "agent.turns": 2,
             "agent.tool_calls": 1})


def s_defekte_zeile():
    p = Protokoll(16).mensch("Schreib.").assistent()
    p.roh(b'{"type":"assistant","message":{"id":"msg_x","conte')
    return ("Abgeschnittene letzte Zeile",
            "Eine nicht lesbare Zeile wird gezählt, der Rest bleibt gültig.", ["robust"], p,
            {"transcript.invalid_lines": 1, "transcript.lines": 3,
             "human": {**NULL_H, "prompts": 1}})


def s_doppelt():
    p = Protokoll(17).mensch("Prüfe.")
    t = _bash(p, "pytest")
    p.ergebnis(t, ABGELEHNT, fehler=True, toolDenialKind="user-rejected")
    p.ergebnis(t, ABGELEHNT, fehler=True, toolDenialKind="user-rejected")
    t2 = _bash(p, "pytest -x")
    p.ergebnis(t2, "1 passed").ergebnis(t2, "1 passed")
    p.mensch("Jetzt passt es.")
    return ("Doppelte Ergebnisse nach Fortsetzen zählen einmal",
            "Gleiche tool_use_id zweimal: eine Ablehnung, ein Testlauf; abgelehnter Test zählt "
            "nicht als Testlauf.", ["robust", "ablehnung", "tests"], p,
            {"human": {**NULL_H, "prompts": 2, "rejections": 1, "corrections": 1},
             "outcome": {"commits": 0, "test_runs": 1, "test_runs_ok": 1}})


def s_bild_allein():
    p = Protokoll(18).mensch_bild().assistent("Ich sehe einen Fehler im Formular.")
    p.mensch_bild("Und hier?")
    return ("Auftrag nur als Bild",
            "Ein Bildschirmfoto ohne Text ist ein Auftrag der Person; mit Text auch.", ["bild"],
            p, {"human": {**NULL_H, "prompts": 2}})


def s_mehrere_ergebnisse():
    p = Protokoll(19).mensch("Prüfe und räume auf.")
    t1 = _bash(p, "pytest -q")
    t2 = _bash(p, "rm -rf dist")
    p.ergebnisse([
        {"tool_use_id": t1, "type": "tool_result", "content": "4 passed"},
        {"tool_use_id": t2, "type": "tool_result", "content": ABGELEHNT, "is_error": True},
    ])
    p.mensch("dist bleibt.").assistent()
    return ("Zwei Ergebnisse in einem Datensatz",
            "Paralleler Aufruf: ein Testlauf grün, eine Ablehnung (am Text erkannt); danach "
            "eine Korrektur.", ["ablehnung", "tests", "parallel"], p,
            {"human": {**NULL_H, "prompts": 2, "rejections": 1, "corrections": 1},
             "outcome": {"commits": 0, "test_runs": 1, "test_runs_ok": 1}})


def s_ergebnis_als_liste():
    p = Protokoll(20).mensch("Schreib die Datei.")
    t = p.werkzeug("Write", {"file_path": "/home/beispiel/projekt/x.md", "content": "x"})
    p.ergebnisse([{"tool_use_id": t, "type": "tool_result", "is_error": True,
                   "content": [{"type": "text", "text": ABGELEHNT}]}])
    p.assistent()
    return ("Ablehnung als Liste von Textblöcken",
            "tool_result.content als Liste: der Ablehnungstext wird auch dort erkannt.",
            ["ablehnung"], p, {"human": {**NULL_H, "prompts": 1, "rejections": 1}})


def s_seitenstrang():
    p = Protokoll(21).mensch("Lass den Unteragenten prüfen.")
    t = p.werkzeug("Bash", {"command": "rm -rf tmp"}, isSidechain=True)
    p.ergebnis(t, ABGELEHNT, fehler=True, isSidechain=True, toolDenialKind="user-rejected")
    t2 = p.werkzeug("Edit", {"file_path": "/home/beispiel/projekt/y.md", "old_string": "a",
                             "new_string": "b"}, isSidechain=True)
    p.ergebnis(t2, "ok", isSidechain=True, toolUseResult={"userModified": True})
    p._schreibe(p._basis("attachment", isSidechain=True,
                         attachment={"type": "edited_text_file", "filename": "/x", "snippet": ""}))
    p.assistent()
    return ("Seitenstrang zählt nicht zur Person",
            "Ablehnung, Übernahme und Fremdänderung im Seitenstrang (isSidechain) zählen nicht "
            "als menschliche Mitarbeit; die Werkzeugaufrufe zählen zum Agenten.",
            ["unteragent", "robust"], p,
            {"human": {**NULL_H, "prompts": 1}, "agent.tool_calls": 2,
             "agent.files_written": 1})


def s_zusammenfassung():
    p = Protokoll(22).mensch("Teil eins.").assistent()
    p._schreibe(p._basis("system", subtype="compact_boundary", content="Conversation compacted"))
    p.mensch("Zusammenfassung des bisherigen Gesprächs …", isCompactSummary=True)
    p.mensch("Teil zwei.").assistent()
    return ("Zusammenfassung nach dem Verdichten",
            "Die eingefügte Zusammenfassung (isCompactSummary) ist kein Auftrag; die Aufträge "
            "davor und danach zählen.", ["meta"], p, {"human": {**NULL_H, "prompts": 2}})


def s_abgebrochen():
    p = Protokoll(23).mensch("Teste.")
    t = _bash(p, "pytest")
    p.ergebnis(t, "Tool use was cancelled.", fehler=True, toolDenialKind="cancelled")
    p.mensch("Weiter.").assistent()
    return ("Abgebrochener Werkzeugaufruf",
            "toolDenialKind cancelled: weder Ablehnung noch Sperre noch Testlauf; der nächste "
            "Auftrag ist keine Korrektur.", ["robust", "tests"], p,
            {"human": {**NULL_H, "prompts": 2}, "agent.policy_blocks": 0, "outcome": NULL_O})


def s_hook_genehmigung():
    p = Protokoll(24).mensch("Formatiere.")
    t = _bash(p, "ruff format .")
    p.ergebnis(t, "ok", permissionDecision={"decision": "accept", "source": "hook",
                                            "reasonType": "hook"})
    p.assistent()
    return ("Genehmigung durch einen Hook ist keine der Person",
            "permissionDecision.source hook zählt nicht als approvals.", ["genehmigung"], p,
            {"human": {**NULL_H, "prompts": 1}})


def s_ungeordnet():
    p = Protokoll(25).mensch("A.")              # 09:00:00
    p.warte(115).assistent()                    # 09:02:00
    p.warte(-305).mensch("B, früher datiert.")  # 08:57:00
    p.warte(595).assistent()                    # 09:07:00
    return ("Zeitstempel nicht in Reihenfolge",
            "Zeiten werden sortiert: 08:57 → 09:00 → 09:02 → 09:07, alle Lücken ≤ 600 s; aktiv "
            "600 s.", ["zeit", "robust"], p,
            {"active_seconds": 600, "started": "2026-11-06T08:57:00Z",
             "ended": "2026-11-06T09:07:00Z"})


def s_koordinator():
    p = Protokoll(26, version="2.1.309").mensch("Fang an.")
    p.mensch("Hinweis der Koordination", herkunft=None, isMeta=True,
             origin={"kind": "coordinator"})
    p.anhang({"type": "queued_command", "prompt": "Nachricht der Koordination", "isMeta": True,
              "origin": {"kind": "coordinator"}})
    p.mensch("Koordination ohne isMeta", herkunft=None, origin={"kind": "coordinator"})
    p.assistent()
    return ("Nachrichten einer koordinierenden Sitzung",
            "origin.kind coordinator (ab 2.1.266) ist nie die Person: mit isMeta zählt es gar "
            "nicht, ohne isMeta als system.", ["herkunft", "drift"], p,
            {"human": {**NULL_H, "prompts": 1}, "other_prompts.system": 1,
             "other_prompts.unknown": 0})


def s_zeitrand():
    p = Protokoll(27).mensch("Zweiter Auftrag.")                                    # 09:00:00
    p.mensch("Zeit in UTC im Jahr 10000.", timestamp="9999-12-31T23:59:59-05:00")
    p.mensch("Zeit in UTC im Jahr null.", timestamp="0001-01-01T00:00:00+05:00")
    p.warte(-10)
    p.assistent()                                                                   # 09:00:05
    # Erste Zeile: loses Ersatzzeichen in Sitzung und Ordner (gültiges JSON, kein gültiges UTF-8)
    erste = ('{"type":"user","timestamp":"2026-11-06T08:59:55Z","sessionId":"\\ud800ab",'
             '"cwd":"/p/\\udfff","turnOrigin":"human","message":{"role":"user",'
             '"content":"Erster Auftrag."}}\n')
    p.zeilen.insert(0, erste.encode("ascii"))
    return ("Zeit außerhalb des Bereichs, loses Ersatzzeichen",
            "Eine Zeit, die in UTC vor Jahr 1 oder nach Jahr 9999 läge, zählt nicht als Zeit; ihr "
            "Auftrag zählt trotzdem. Ein loses Ersatzzeichen in Sitzung und Ordner bricht nichts: "
            "Zeiten 08:59:55, 09:00:00, 09:00:05; aktiv 10 s.", ["zeit", "robust"], p,
            {"human": {**NULL_H, "prompts": 4}, "active_seconds": 10,
             "started": "2026-11-06T08:59:55Z", "ended": "2026-11-06T09:00:05Z"})


SZENARIEN = [s_minimal, s_ablehnung, s_ablehnung_alt, s_unterbrechung, s_mitten_im_zug,
             s_genehmigung, s_uebernahme, s_fremd_bearbeitet, s_richtlinie, s_tests_und_commits,
             s_herkunft, s_meta_und_marken, s_zeiten, s_unteragent_und_schreiben, s_modelle,
             s_defekte_zeile, s_doppelt, s_bild_allein, s_mehrere_ergebnisse,
             s_ergebnis_als_liste, s_seitenstrang, s_zusammenfassung, s_abgebrochen,
             s_hook_genehmigung, s_ungeordnet, s_koordinator, s_zeitrand]


def _erwartet(werte: dict) -> dict:
    e = {}
    for pfad, wert in werte.items():
        if isinstance(wert, dict):
            for k, v in wert.items():
                e[f"{pfad}.{k}"] = {"exakt": v}
        elif isinstance(wert, list):
            e[pfad] = {"menge": wert}
        else:
            e[pfad] = {"exakt": wert}
    return e


def bauen(ziel: Path) -> list[Path]:
    (ziel / "faelle").mkdir(parents=True, exist_ok=True)
    (ziel / "daten").mkdir(parents=True, exist_ok=True)
    geschrieben = []
    for nr, szenario in enumerate(SZENARIEN, start=1):
        titel, beschreibung, tags, p, werte = szenario()
        daten = p.bytes()
        rel = f"daten/{nr:04d}.jsonl"
        (ziel / rel).write_bytes(daten)
        fall = {
            "schema": "pruefstand/fall/v1",
            "id": f"steerbook-cc/2026/{nr:04d}",
            "art": "aufgabe",
            "titel": titel,
            "beschreibung": beschreibung,
            "eingabe": {"transkript": "transkript", "salz_hex": SALZ_HEX},
            "dateien": [{"name": "transkript", "pfad": rel,
                         "sha256": hashlib.sha256(daten).hexdigest()}],
            "erwartet": _erwartet(werte),
            "gueltig_ab": "2026-11-06",
            "gueltig_bis": None,
            "status": "entwurf",
            "herkunft": {"erzeugt": "ki", "quelle": QUELLE, "erzeugt_am": "2026-11-06"},
            "tags": tags,
        }
        pfad = ziel / "faelle" / f"{nr:04d}.yaml"
        pfad.write_text(yaml.safe_dump(fall, sort_keys=False, allow_unicode=True, width=100),
                        encoding="utf-8")
        geschrieben += [ziel / rel, pfad]
    return geschrieben


if __name__ == "__main__":
    ziel = Path(sys.argv[1]) if len(sys.argv) > 1 else HIER
    for p in bauen(ziel):
        print(p)
