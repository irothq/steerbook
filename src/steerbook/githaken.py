# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Git-Haken `prepare-commit-msg`: hängt die Zeile `Assisted-by` der letzten Sitzung an.

Eingerichtet wird nur mit `--apply`, ein fremder Haken wird nie überschrieben, der Haken selbst
hält nie einen Commit auf (jeder Fehler endet still mit Code 0).
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

NAME = "prepare-commit-msg"
MARKE = "# steerbook-git-haken"


class GitFehler(ValueError):
    pass


def haken_pfad(repo: Path) -> Path:
    """Wo git die Haken dieses Arbeitsordners sucht (beachtet `core.hooksPath`)."""
    try:
        r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--git-path", "hooks"],
                           capture_output=True, text=True, timeout=30)
    except OSError as e:
        raise GitFehler(f"git nicht aufrufbar: {e.strerror or e}") from None
    if r.returncode != 0:
        raise GitFehler(f"{repo}: kein git-Arbeitsordner")
    pfad = Path(r.stdout.strip())
    return (pfad if pfad.is_absolute() else Path(repo) / pfad) / NAME


def skript(befehl: str) -> str:
    return (
        "#!/bin/sh\n"
        f"{MARKE}\n"
        "# Fügt dem Commit die Zeile «Assisted-by» der letzten Sitzung dieses Ordners hinzu.\n"
        "# Eingerichtet mit «steerbook git-hook-install», entfernt mit «git-hook-remove».\n"
        f'{befehl} commit-trailer "$@" >/dev/null 2>&1 || true\n'
        "exit 0\n"
    )


def ist_eigener(pfad: Path) -> bool:
    try:
        return MARKE in pfad.read_text(encoding="utf-8")
    except (OSError, ValueError):
        return False


def einrichten(pfad: Path, befehl: str) -> str:
    """→ «neu» oder «schon». Ein Haken, der nicht von Steerbook ist, wird nie überschrieben."""
    if pfad.exists():
        if ist_eigener(pfad):
            return "schon"
        raise GitFehler(f"{pfad}: es gibt schon einen {NAME}-Haken, der nicht von Steerbook ist; "
                        f"nichts geändert")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(skript(befehl), encoding="utf-8")
    os.chmod(pfad, 0o755)
    return "neu"


def entfernen(pfad: Path) -> bool:
    if pfad.exists() and ist_eigener(pfad):
        pfad.unlink()
        return True
    return False
