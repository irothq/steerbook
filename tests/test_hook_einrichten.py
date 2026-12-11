# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 15: Hook in Claude Code mit einem Befehl einrichten und entfernen.

Alles gegen Dateien im Prüfordner (`--settings`), nie gegen die echte `~/.claude/settings.json`.
Ohne `--apply` wird nichts geschrieben; mit `--apply` bleibt alles andere in der Datei erhalten.
"""

from __future__ import annotations

import json
import subprocess

import pytest
from hilfen import WURZEL

from steerbook import cli

BEFEHL = "/opt/steerbook/bin/steerbook hook-sessionend"


def _lauf(capsys, *args):
    code = cli.main([str(a) for a in args])
    aus = capsys.readouterr()
    return code, aus.out, aus.err


def _lesen(pfad):
    return json.loads(pfad.read_text(encoding="utf-8"))


def _eintraege(einstellungen: dict) -> list[dict]:
    return [h for gruppe in einstellungen.get("hooks", {}).get("SessionEnd", [])
            for h in gruppe.get("hooks", [])]


def test_ohne_apply_wird_nichts_geschrieben(tmp_path, capsys):
    pfad = tmp_path / "settings.json"
    code, out, err = _lauf(capsys, "hook-install", "--settings", pfad, "--command", BEFEHL)
    assert code == 0 and not pfad.exists()
    assert BEFEHL in out and "--apply" in out and "nichts geschrieben" in out.lower()


def test_apply_legt_die_datei_an(tmp_path, capsys):
    pfad = tmp_path / "neu" / "settings.json"
    code, out, _ = _lauf(capsys, "hook-install", "--settings", pfad, "--command", BEFEHL,
                         "--apply")
    assert code == 0
    assert _lesen(pfad) == {"hooks": {"SessionEnd": [
        {"hooks": [{"type": "command", "command": BEFEHL, "timeout": 5}]}]}}
    assert "eingerichtet" in out


def test_apply_behaelt_alles_andere_und_sichert_die_datei(tmp_path, capsys):
    pfad = tmp_path / "settings.json"
    vorher = {
        "model": "x", "permissions": {"allow": ["Bash(ls)"]},
        "hooks": {
            "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "a"}]}],
            "SessionEnd": [{"hooks": [{"type": "command", "command": "anderes-werkzeug end"}]}],
        },
    }
    pfad.write_text(json.dumps(vorher, indent=2), encoding="utf-8")
    code, _, _ = _lauf(capsys, "hook-install", "--settings", pfad, "--command", BEFEHL, "--apply")
    assert code == 0
    nachher = _lesen(pfad)
    assert nachher["model"] == "x" and nachher["permissions"] == vorher["permissions"]
    assert nachher["hooks"]["PreToolUse"] == vorher["hooks"]["PreToolUse"]
    befehle = [h["command"] for h in _eintraege(nachher)]
    assert befehle == ["anderes-werkzeug end", BEFEHL]
    sicherung = tmp_path / "settings.json.steerbook-sicherung"
    assert json.loads(sicherung.read_text(encoding="utf-8")) == vorher


def test_zweites_einrichten_aendert_nichts(tmp_path, capsys):
    pfad = tmp_path / "settings.json"
    _lauf(capsys, "hook-install", "--settings", pfad, "--command", BEFEHL, "--apply")
    erste = pfad.read_bytes()
    code, out, _ = _lauf(capsys, "hook-install", "--settings", pfad, "--command", BEFEHL,
                         "--apply")
    assert code == 0 and pfad.read_bytes() == erste and "schon eingerichtet" in out
    assert len(_eintraege(_lesen(pfad))) == 1


@pytest.mark.parametrize("inhalt", ["{kaputt", "[1, 2]", '{"hooks": []}',
                                    '{"hooks": {"SessionEnd": {}}}'])
def test_unbrauchbare_einstellungen_bleiben_unberuehrt(tmp_path, capsys, inhalt):
    pfad = tmp_path / "settings.json"
    pfad.write_text(inhalt, encoding="utf-8")
    code, _, err = _lauf(capsys, "hook-install", "--settings", pfad, "--command", BEFEHL,
                         "--apply")
    assert code == 2 and err.startswith("FEHLER: ") and "Traceback" not in err
    assert pfad.read_text(encoding="utf-8") == inhalt
    assert not list(tmp_path.glob("*.steerbook-sicherung"))


def test_entfernen_nimmt_nur_den_eigenen_eintrag(tmp_path, capsys):
    pfad = tmp_path / "settings.json"
    fremd = {"type": "command", "command": "anderes-werkzeug end"}
    pfad.write_text(json.dumps({"x": 1, "hooks": {"SessionEnd": [{"hooks": [fremd]}]}}),
                    encoding="utf-8")
    _lauf(capsys, "hook-install", "--settings", pfad, "--command", BEFEHL, "--apply")
    code, out, _ = _lauf(capsys, "hook-remove", "--settings", pfad, "--apply")
    assert code == 0 and "entfernt" in out
    nachher = _lesen(pfad)
    assert nachher == {"x": 1, "hooks": {"SessionEnd": [{"hooks": [fremd]}]}}


def test_entfernen_raeumt_leere_behaelter_auf(tmp_path, capsys):
    pfad = tmp_path / "settings.json"
    _lauf(capsys, "hook-install", "--settings", pfad, "--command", BEFEHL, "--apply")
    code, _, _ = _lauf(capsys, "hook-remove", "--settings", pfad, "--apply")
    assert code == 0 and _lesen(pfad) == {}


def test_entfernen_ohne_eintrag_schreibt_nichts(tmp_path, capsys):
    pfad = tmp_path / "settings.json"
    pfad.write_text('{"a":1}', encoding="utf-8")
    code, out, _ = _lauf(capsys, "hook-remove", "--settings", pfad, "--apply")
    assert code == 0 and "nicht eingerichtet" in out
    assert pfad.read_text(encoding="utf-8") == '{"a":1}'
    code, out, _ = _lauf(capsys, "hook-remove", "--settings", tmp_path / "gibt-es-nicht.json",
                         "--apply")
    assert code == 0 and "nicht eingerichtet" in out


def test_entfernen_ohne_apply_zeigt_nur(tmp_path, capsys):
    pfad = tmp_path / "settings.json"
    _lauf(capsys, "hook-install", "--settings", pfad, "--command", BEFEHL, "--apply")
    vorher = pfad.read_bytes()
    code, out, _ = _lauf(capsys, "hook-remove", "--settings", pfad)
    assert code == 0 and pfad.read_bytes() == vorher and "--apply" in out


def test_vorgabebefehl_nennt_diesen_interpreter_und_den_hook(tmp_path, capsys):
    pfad = tmp_path / "settings.json"
    _lauf(capsys, "hook-install", "--settings", pfad, "--apply")
    (eintrag,) = _eintraege(_lesen(pfad))
    assert eintrag["type"] == "command" and eintrag["timeout"] == 5
    assert "hook-sessionend" in eintrag["command"] and "steerbook" in eintrag["command"]


def test_eingerichteter_befehl_laeuft_wie_in_claude_code(tmp_path, capsys):
    """Die Zeichenkette aus der Datei, mit Hook-JSON auf stdin, reiht einen Eintrag ein."""
    pfad = tmp_path / "settings.json"
    _lauf(capsys, "hook-install", "--settings", pfad, "--apply")
    (eintrag,) = _eintraege(_lesen(pfad))
    heim = tmp_path / "heim"
    log = tmp_path / "x.jsonl"
    r = subprocess.run(
        eintrag["command"], shell=True, input=json.dumps(
            {"session_id": "s", "transcript_path": str(log), "hook_event_name": "SessionEnd"}),
        capture_output=True, text=True, timeout=60,
        env={"PYTHONPATH": str(WURZEL / "src"), "PATH": "/usr/bin:/bin",
             "STEERBOOK_HOME": str(heim), "HOME": str(tmp_path)})
    assert r.returncode == 0, r.stderr
    # Der Hintergrundlauf kann schon weiter sein; in jedem Zeitpunkt nach dem Einreihen steht der
    # Eintrag entweder in der Warteschlange, in Arbeit, oder (Protokoll fehlt) als Fehler vermerkt.
    def text(name):
        return (heim / name).read_text() if (heim / name).exists() else ""

    sichtbar = (str(log) in text("warteschlange.jsonl")
                or str(log) in text("warteschlange.in-arbeit.jsonl")
                or "protokoll_fehlt" in text("fehler.jsonl"))
    assert sichtbar, sorted(p.name for p in heim.iterdir())


def test_status_zeigt_den_hook(tmp_path, capsys, monkeypatch):
    pfad = tmp_path / "settings.json"
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / ".claude").mkdir()
    code, out, _ = _lauf(capsys, "--heim", tmp_path / "h", "status", "--json")
    assert json.loads(out)["hook"] is False
    _lauf(capsys, "hook-install", "--settings", tmp_path / ".claude" / "settings.json",
          "--command", BEFEHL, "--apply")
    code, out, _ = _lauf(capsys, "--heim", tmp_path / "h", "status", "--json")
    assert json.loads(out)["hook"] is True
    _, text, _ = _lauf(capsys, "--heim", tmp_path / "h", "status")
    assert "Hook:" in text and "eingerichtet" in text
    assert not pfad.exists()
