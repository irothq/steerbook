# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 7: Assisted-by und Changelog-Absatz aus dem Sitzungsnachweis; git liest die Trailer."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys

import pytest
from hilfen import WURZEL, grund_record

from steerbook.trailer import assisted_by, nachricht_ergaenzen, steerbook_trailer, zusammenfassung

GIT = shutil.which("git") or "/usr/bin/git"


def test_assisted_by_nach_llvm():
    r = grund_record(models=["claude-opus-5-5", "claude-fable-5-1"])
    assert assisted_by(r) == "Assisted-by: claude-code 2.1.257 (claude-opus-5-5, claude-fable-5-1)"
    ohne = grund_record(models=[], tool={"name": "claude-code", "version": "unbekannt"})
    assert assisted_by(ohne) == "Assisted-by: claude-code"


def test_zusammenfassung_von_hand():
    """grund_record: 6 Aufträge, 2 Eingriffe, 1 Ablehnung, 2 Korrekturen, 55 Aufrufe, 3 Tests."""
    text = zusammenfassung(grund_record())
    assert text.startswith("Tool use: claude-code 2.1.257 (claude-opus-5-5), 55 tool calls by")
    assert "Human input: 6 prompts, 2 interventions, 1 rejected tool call, 2 corrections." in text
    assert "Tests run in the session: 3 (2 passed)." in text
    assert "Signed-off-by" not in text


def test_einzahl_und_ohne_tests():
    r = grund_record(human__prompts=1, human__interventions=1, human__interruptions=1,
                     human__rejections=0, human__corrections=1, agent__tool_calls=1,
                     outcome={"commits": 0, "test_runs": 0, "test_runs_ok": 0})
    text = zusammenfassung(r)
    assert "1 tool call by" in text and "1 prompt, 1 intervention, 0 rejected tool calls, " \
        "1 correction." in text
    assert "Tests run" not in text


@pytest.mark.parametrize("nachricht", [
    "Fix: Rundung\n",
    "Fix: Rundung\n\nLängere Erklärung.\n",
    "Fix: Rundung\n\nErklärung.\n\nFixes: abc123\nReviewed-by: A <a@b.c>\n",
])
def test_git_liest_die_trailer(tmp_path, nachricht):
    r = grund_record()
    neu = nachricht_ergaenzen(nachricht, r)
    p = subprocess.run([GIT, "interpret-trailers", "--parse"], input=neu, capture_output=True,
                       text=True, timeout=30)
    assert p.returncode == 0, p.stderr
    zeilen = p.stdout.strip().splitlines()
    assert zeilen[-2:] == [assisted_by(r), steerbook_trailer(r)]
    assert not any(z.startswith("Signed-off-by") for z in zeilen)
    assert neu.startswith(nachricht.rstrip("\n"))


def test_befehlszeile(tmp_path):
    datei = tmp_path / "r.json"
    datei.write_text(json.dumps(grund_record()))
    umgebung = {"PYTHONPATH": str(WURZEL / "src"), "PATH": "/usr/bin:/bin"}
    p = subprocess.run([sys.executable, "-m", "steerbook.cli", "trailer", str(datei),
                        "--zusammenfassung"], capture_output=True, text=True, env=umgebung,
                       timeout=30)
    assert p.returncode == 0, p.stderr
    zeilen = p.stdout.strip().splitlines()
    assert zeilen[0].startswith("Tool use:") and zeilen[-1].startswith("Steerbook-Record: urn:")
    kaputt = tmp_path / "k.json"
    kaputt.write_text(json.dumps({**grund_record(), "human": {}}))
    p = subprocess.run([sys.executable, "-m", "steerbook.cli", "trailer", str(kaputt)],
                       capture_output=True, text=True, env=umgebung, timeout=30)
    assert p.returncode == 2
