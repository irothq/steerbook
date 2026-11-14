# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Angaben für Commit-Nachrichten aus einem Sitzungsnachweis.

- `Assisted-by:` nach der LLVM-Richtlinie («Assisted-by: <name of code assistant>»,
  llvm.org/docs/AIToolPolicy.html, gelesen 06.11.2026).
- Ein kurzer englischer Absatz für das Changelog, wie ihn die Kernel-Richtlinie
  (Documentation/process/generated-content.rst) erbittet: welche Werkzeuge, wie viel Hilfe,
  wie getestet. Ohne Inhalt der Sitzung: der Nachweis enthält keinen.
- Nie `Signed-off-by:` — das bestätigt nur ein Mensch (DCO).
"""

from __future__ import annotations


def assisted_by(record: dict) -> str:
    werkzeug = record["tool"]["name"]
    if record["tool"].get("version") not in (None, "unbekannt"):
        werkzeug += f" {record['tool']['version']}"
    modelle = ", ".join(record["models"])
    return f"Assisted-by: {werkzeug}" + (f" ({modelle})" if modelle else "")


def steerbook_trailer(record: dict) -> str:
    return f"Steerbook-Record: {record['id']}"


def _mal(n: int, einzahl: str, mehrzahl: str | None = None) -> str:
    return f"{n} {einzahl if n == 1 else (mehrzahl or einzahl + 's')}"


def zusammenfassung(record: dict) -> str:
    h, a, o = record["human"], record["agent"], record["outcome"]
    teile = [
        f"Tool use: {assisted_by(record).removeprefix('Assisted-by: ')}, "
        f"{_mal(a['tool_calls'], 'tool call')} by the agent.",
        f"Human input: {_mal(h['prompts'], 'prompt')}, {_mal(h['interventions'], 'intervention')}, "
        f"{_mal(h['rejections'], 'rejected tool call')}, {_mal(h['corrections'], 'correction')}.",
    ]
    if o["test_runs"]:
        teile.append(f"Tests run in the session: {o['test_runs']} ({o['test_runs_ok']} passed).")
    teile.append(f"Counts from Steerbook record {record['id']} (self-attested, reproducible).")
    return " ".join(teile)


def nachricht_ergaenzen(nachricht: str, record: dict, mit_record: bool = True) -> str:
    """Hängt die Trailer an den Trailer-Block an (mit Leerzeile davor, falls es keinen gibt)."""
    zeilen = [assisted_by(record)] + ([steerbook_trailer(record)] if mit_record else [])
    text = nachricht.rstrip("\n")
    letzter_absatz = text.rsplit("\n\n", 1)[-1]
    ist_trailerblock = all(":" in z and not z.startswith(" ") for z in letzter_absatz.splitlines())
    trenner = "\n" if ist_trailerblock and "\n\n" in text else "\n\n"
    return text + trenner + "\n".join(zeilen) + "\n"
