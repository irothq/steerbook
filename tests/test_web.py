# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Die Webseite (`web/`): baut ohne Marken-Dateien, besteht ihre eigene Prüfung, trägt keine
persönlichen Pfade, und ihre Zahlen stammen aus dem Repository."""

from __future__ import annotations

import os
import re
import subprocess
import sys

import pytest
from hilfen import WURZEL

WEB = WURZEL / "web"
pytestmark = pytest.mark.skipif(not (WEB / "build.py").exists(), reason="web/ nicht vorhanden")


def _lauf(skript: str):
    env = {k: v for k, v in os.environ.items() if not k.startswith("IROT_")}
    return subprocess.run([sys.executable, str(WEB / skript)], cwd=WURZEL, env=env,
                          capture_output=True, text=True, timeout=300)


@pytest.fixture(scope="module")
def gebaut():
    r = _lauf("build.py")
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def test_baut_ohne_markendateien_und_besteht_die_pruefung(gebaut):
    assert "no logo" in gebaut and "no irot Sans" in gebaut
    r = _lauf("check.py")
    assert r.returncode == 0, r.stdout + r.stderr
    assert not (WEB / "dist" / "fonts").exists() and not (WEB / "dist" / "img").exists()


def test_keine_persoenlichen_pfade_in_web():
    for pfad in WEB.rglob("*"):
        if pfad.is_file() and "dist" not in pfad.parts and pfad.suffix in {".py", ".md"}:
            text = pfad.read_text(encoding="utf-8")
            for teil in ("/Us" + "ers/", "/ho" + "me/"):  # geteilt: findet sich nicht selbst
                assert teil not in text, pfad


def test_zahlen_der_seiten_stammen_aus_dem_repo(gebaut):
    tests = sum(len(re.findall(r"^def test_", p.read_text(encoding="utf-8"), re.M))
                for p in (WURZEL / "tests").glob("test_*.py"))
    faelle = len(list((WURZEL / "korpus" / "steerbook-cc" / "faelle").glob("*.yaml")))
    start = (WEB / "dist" / "en" / "index.html").read_text(encoding="utf-8")
    assert f"{tests} test functions" in start and f"{faelle} synthetic cases" in start
