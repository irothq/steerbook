# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Block 17: `Assisted-by` automatisch in jede Commit-Nachricht (letzte Sitzung des Projekts).

Zuordnung über den gesalzenen Verweis auf den Arbeitsordner (`project_ref`): der Ordner, in dem
`git commit` läuft, muss der sein, in dem die Sitzung lief. Alles mit echtem git im Prüfordner.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from steerbook import cli
from steerbook.beweis import record_signieren
from steerbook.extrakt import aus_claude_code
from steerbook.wallet import DATEI as WALLET_DATEI

MODELL = "claude-opus-5-5"
ZEIT = "%Y-%m-%dT%H:%M:%SZ"


def _heim(tmp_path: Path, wallet) -> Path:
    heim = tmp_path / "heim"
    (heim / "records").mkdir(parents=True)
    shutil.copy(wallet.ort / WALLET_DATEI, heim)
    return heim


def _sitzung(heim: Path, wallet, cwd: str, ende: datetime, name: str, version="2.1.300"):
    """Eine Sitzung, die in `cwd` lief und zur Zeit `ende` aufhörte, als signierter Nachweis."""
    log = heim / f"{name}.jsonl"
    zeilen = [
        {"type": "user", "timestamp": (ende - timedelta(minutes=5)).strftime(ZEIT),
         "sessionId": name, "cwd": cwd, "version": version, "turnOrigin": "human",
         "message": {"role": "user", "content": "bitte"}},
        {"type": "assistant", "timestamp": ende.strftime(ZEIT), "sessionId": name, "cwd": cwd,
         "version": version, "message": {"id": f"m-{name}", "role": "assistant", "model": MODELL,
                                          "content": [{"type": "text", "text": "ok"}]}},
    ]
    log.write_text("\n".join(json.dumps(z) for z in zeilen) + "\n", encoding="utf-8")
    record = record_signieren(aus_claude_code(log, wallet.salz), wallet)
    (heim / "records" / f"{name}.json").write_text(json.dumps(record), encoding="utf-8")
    return record


def _lauf(capsys, *args):
    code = cli.main([str(a) for a in args])
    aus = capsys.readouterr()
    return code, aus.out, aus.err


JETZT = datetime(2026, 12, 11, 12, 0, 0, tzinfo=UTC)
JETZT_TEXT = JETZT.strftime(ZEIT)


def test_aktuell_findet_die_sitzung_des_ordners(tmp_path, wallet, capsys):
    heim = _heim(tmp_path, wallet)
    r = _sitzung(heim, wallet, "/arbeit/projekt", JETZT - timedelta(hours=1), "a")
    code, out, _ = _lauf(capsys, "--heim", heim, "trailer", "--aktuell", "--ordner",
                         "/arbeit/projekt", "--zeitpunkt", JETZT_TEXT)
    assert code == 0
    assert out.splitlines() == [f"Assisted-by: claude-code 2.1.300 ({MODELL})",
                                f"Steerbook-Record: {r['id']}"]


def test_aktuell_nimmt_die_juengste_und_ignoriert_andere_projekte(tmp_path, wallet, capsys):
    heim = _heim(tmp_path, wallet)
    _sitzung(heim, wallet, "/arbeit/projekt", JETZT - timedelta(hours=5), "alt", version="2.1.1")
    neu = _sitzung(heim, wallet, "/arbeit/projekt", JETZT - timedelta(hours=2), "neu")
    _sitzung(heim, wallet, "/arbeit/anderes", JETZT - timedelta(minutes=1), "fremd")
    _, out, _ = _lauf(capsys, "--heim", heim, "trailer", "--aktuell", "--ordner",
                      "/arbeit/projekt", "--zeitpunkt", JETZT_TEXT)
    assert neu["id"] in out and "2.1.1" not in out


@pytest.mark.parametrize("stunden, soll", [(11, True), (13, False)])
def test_aktuell_zu_alte_sitzungen_zaehlen_nicht(tmp_path, wallet, capsys, stunden, soll):
    heim = _heim(tmp_path, wallet)
    _sitzung(heim, wallet, "/arbeit/projekt", JETZT - timedelta(hours=stunden), "a")
    code, out, err = _lauf(capsys, "--heim", heim, "trailer", "--aktuell", "--ordner",
                           "/arbeit/projekt", "--zeitpunkt", JETZT_TEXT)  # Vorgabe: 12 Stunden
    assert (code == 0) is soll
    if not soll:
        assert code == 1 and out == "" and "keine Sitzung" in err
    code, _, _ = _lauf(capsys, "--heim", heim, "trailer", "--aktuell", "--ordner",
                       "/arbeit/projekt", "--zeitpunkt", JETZT_TEXT, "--max-alter", "14")
    assert code == 0


def test_aktuell_folgt_einem_symlink_auf_den_echten_ordner(tmp_path, wallet, capsys):
    heim = _heim(tmp_path, wallet)
    echt = tmp_path / "echt"
    echt.mkdir()
    link = tmp_path / "link"
    link.symlink_to(echt)
    r = _sitzung(heim, wallet, str(echt.resolve()), JETZT - timedelta(hours=1), "a")
    code, out, _ = _lauf(capsys, "--heim", heim, "trailer", "--aktuell", "--ordner", link,
                         "--zeitpunkt", JETZT_TEXT)
    assert code == 0 and r["id"] in out


def test_trailer_verlangt_genau_eines_von_datei_und_aktuell(tmp_path, capsys):
    datei = tmp_path / "r.json"
    datei.write_text("{}", encoding="utf-8")
    for args in (["trailer"], ["trailer", datei, "--aktuell"]):
        code, out, err = _lauf(capsys, *args)
        assert code == 2 and out == "" and "entweder" in err and "--aktuell" in err


def test_aktuell_ohne_wallet_ist_keine_sitzung_und_legt_nichts_an(tmp_path, capsys):
    heim = tmp_path / "leer"
    code, out, err = _lauf(capsys, "--heim", heim, "trailer", "--aktuell", "--ordner", "/x")
    assert code == 1 and out == "" and "keine Sitzung" in err and not heim.exists()


# -- Commit-Nachricht: Trailer vor den Kommentarzeilen, nie doppelt ------------------------------

NACHRICHT = ("Neue Funktion\n\nText der Beschreibung.\n\n"
             "# Bitte die Nachricht eingeben.\n# Zeilen mit # zählen nicht.\n")


def test_commit_trailer_setzt_vor_die_kommentare_und_nie_doppelt(tmp_path, wallet, capsys):
    heim = _heim(tmp_path, wallet)
    _sitzung(heim, wallet, "/arbeit/projekt", JETZT - timedelta(hours=1), "a")
    datei = tmp_path / "COMMIT_EDITMSG"
    datei.write_text(NACHRICHT, encoding="utf-8")
    argv = ["--heim", heim, "commit-trailer", datei, "--ordner", "/arbeit/projekt",
            "--zeitpunkt", JETZT_TEXT]
    code, _, _ = _lauf(capsys, *argv)
    assert code == 0
    text = datei.read_text(encoding="utf-8")
    assert text.count("Assisted-by:") == 1 and text.count("Steerbook-Record:") == 1
    assert text.index("Assisted-by:") < text.index("# Bitte")
    assert text.startswith("Neue Funktion\n\nText der Beschreibung.\n\nAssisted-by:")
    erste = text
    _lauf(capsys, *argv)
    assert datei.read_text(encoding="utf-8") == erste


@pytest.mark.parametrize("quelle", ["merge", "squash"])
def test_commit_trailer_laesst_merge_und_squash_in_ruhe(tmp_path, wallet, capsys, quelle):
    heim = _heim(tmp_path, wallet)
    _sitzung(heim, wallet, "/arbeit/projekt", JETZT - timedelta(hours=1), "a")
    datei = tmp_path / "MSG"
    datei.write_text(NACHRICHT, encoding="utf-8")
    code, _, _ = _lauf(capsys, "--heim", heim, "commit-trailer", datei, quelle, "--ordner",
                       "/arbeit/projekt", "--zeitpunkt", JETZT_TEXT)
    assert code == 0 and datei.read_text(encoding="utf-8") == NACHRICHT


def test_commit_trailer_ohne_passende_sitzung_aendert_nichts(tmp_path, wallet, capsys):
    heim = _heim(tmp_path, wallet)
    datei = tmp_path / "MSG"
    datei.write_text(NACHRICHT, encoding="utf-8")
    code, out, err = _lauf(capsys, "--heim", heim, "commit-trailer", datei, "--ordner", "/x")
    assert code == 0 and out == "" and datei.read_text(encoding="utf-8") == NACHRICHT


# -- echtes git ---------------------------------------------------------------------------------

def _git(repo: Path, *args, env=None, check=True):
    basis = {"PATH": os.environ["PATH"], "HOME": str(repo.parent), "GIT_CONFIG_NOSYSTEM": "1",
             "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@x.invalid",
             "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@x.invalid"}
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                       env={**basis, **(env or {})})
    if check:
        assert r.returncode == 0, r.stderr
    return r


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    _git(r, "init", "-q", ".")
    return r


def _nachricht(repo: Path) -> str:
    return _git(repo, "log", "-1", "--format=%B").stdout


def _haken(repo: Path) -> Path:
    return repo / ".git" / "hooks" / "prepare-commit-msg"


def test_haken_ohne_apply_schreibt_nichts(repo, capsys):
    code, out, _ = _lauf(capsys, "git-hook-install", "--repo", repo)
    assert code == 0 and not _haken(repo).exists() and "--apply" in out


def test_commit_bekommt_den_trailer_und_amend_verdoppelt_ihn_nicht(tmp_path, repo, wallet, capsys):
    heim = _heim(tmp_path, wallet)
    record = _sitzung(heim, wallet, str(repo.resolve()), datetime.now(UTC) - timedelta(minutes=1),
                      "a")
    code, out, _ = _lauf(capsys, "git-hook-install", "--repo", repo, "--apply")
    assert code == 0 and "eingerichtet" in out
    assert _haken(repo).stat().st_mode & stat.S_IXUSR
    env = {"STEERBOOK_HOME": str(heim)}
    _git(repo, "commit", "-q", "--allow-empty", "-m", "Erste Änderung", env=env)
    text = _nachricht(repo)
    assert text.startswith("Erste Änderung\n\nAssisted-by: claude-code 2.1.300 (")
    assert f"Steerbook-Record: {record['id']}" in text
    _git(repo, "commit", "-q", "--amend", "--no-edit", "--allow-empty", env=env)
    text = _nachricht(repo)
    assert text.count("Assisted-by:") == 1 and text.count("Steerbook-Record:") == 1


def test_commit_in_anderem_ordner_bleibt_ohne_trailer(tmp_path, repo, wallet, capsys):
    heim = _heim(tmp_path, wallet)
    _sitzung(heim, wallet, "/ganz/woanders", datetime.now(UTC) - timedelta(minutes=1), "a")
    _lauf(capsys, "git-hook-install", "--repo", repo, "--apply")
    _git(repo, "commit", "-q", "--allow-empty", "-m", "Nur Text", env={"STEERBOOK_HOME": str(heim)})
    assert _nachricht(repo).strip() == "Nur Text"


@pytest.mark.parametrize("zustand", ["kaputte_wallet", "kein_heim"])
def test_der_haken_haelt_nie_einen_commit_auf(tmp_path, repo, capsys, zustand):
    heim = tmp_path / "heim"
    if zustand == "kaputte_wallet":
        heim.mkdir()
        (heim / WALLET_DATEI).write_text("{kaputt")
    _lauf(capsys, "git-hook-install", "--repo", repo, "--apply")
    _git(repo, "commit", "-q", "--allow-empty", "-m", "Geht trotzdem",
         env={"STEERBOOK_HOME": str(heim)})
    assert _nachricht(repo).strip() == "Geht trotzdem"


def test_fremder_haken_wird_nicht_ueberschrieben(repo, capsys):
    fremd = "#!/bin/sh\necho fremder haken\n"
    _haken(repo).write_text(fremd, encoding="utf-8")
    code, _, err = _lauf(capsys, "git-hook-install", "--repo", repo, "--apply")
    assert code == 2 and err.startswith("FEHLER: ") and "prepare-commit-msg" in err
    assert _haken(repo).read_text(encoding="utf-8") == fremd
    code, out, _ = _lauf(capsys, "git-hook-remove", "--repo", repo, "--apply")
    assert code == 0 and "nicht eingerichtet" in out
    assert _haken(repo).read_text(encoding="utf-8") == fremd


def test_zweites_einrichten_aendert_nichts_und_entfernen_nimmt_den_haken(repo, capsys):
    _lauf(capsys, "git-hook-install", "--repo", repo, "--apply")
    erste = _haken(repo).read_bytes()
    code, out, _ = _lauf(capsys, "git-hook-install", "--repo", repo, "--apply")
    assert code == 0 and "schon eingerichtet" in out and _haken(repo).read_bytes() == erste
    code, out, _ = _lauf(capsys, "git-hook-remove", "--repo", repo)
    assert code == 0 and _haken(repo).exists() and "--apply" in out
    code, out, _ = _lauf(capsys, "git-hook-remove", "--repo", repo, "--apply")
    assert code == 0 and "entfernt" in out and not _haken(repo).exists()


def test_haken_ordner_aus_core_hookspath(tmp_path, repo, capsys):
    eigene = tmp_path / "meine-haken"
    _git(repo, "config", "core.hooksPath", str(eigene))
    code, _, _ = _lauf(capsys, "git-hook-install", "--repo", repo, "--apply")
    assert code == 0 and (eigene / "prepare-commit-msg").exists() and not _haken(repo).exists()


def test_kein_git_ordner_ist_ein_klarer_fehler(tmp_path, capsys):
    code, _, err = _lauf(capsys, "git-hook-install", "--repo", tmp_path, "--apply")
    assert code == 2 and err.startswith("FEHLER: ") and "kein git" in err.lower()
