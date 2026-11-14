# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Nur Testhilfe: vergleicht eine Ausgabe mit `erwartet` eines Prüfstand-Falls.

Der Runner ist Conformbench (früher Prüfstand); hier stehen nur die drei Vergleichsregeln,
die der Korpus `steerbook-cc` benutzt (`exakt`, `zahl`, `menge`), damit die Tests ohne
Nachbarordner laufen.
"""

from __future__ import annotations

_FEHLT = object()


def wert_an(ausgabe, pfad: str):
    ziel = ausgabe
    for teil in pfad.split("."):
        if isinstance(ziel, dict) and teil in ziel:
            ziel = ziel[teil]
        elif isinstance(ziel, list) and teil.isdigit() and int(teil) < len(ziel):
            ziel = ziel[int(teil)]
        else:
            return _FEHLT
    return ziel


def abweichungen(ausgabe: dict, erwartet: dict) -> list[str]:
    fehler = []
    for pfad, regel in erwartet.items():
        ist = wert_an(ausgabe, pfad)
        if ist is _FEHLT:
            fehler.append(f"{pfad}: fehlt")
        elif "exakt" in regel:
            if ist != regel["exakt"] or type(ist) is not type(regel["exakt"]):
                fehler.append(f"{pfad}: {ist!r} statt {regel['exakt']!r}")
        elif "zahl" in regel:
            tol = max(regel.get("toleranz_abs", 0),
                      abs(regel["zahl"]) * regel.get("toleranz_rel", 0))
            if not isinstance(ist, (int, float)) or abs(ist - regel["zahl"]) > tol:
                fehler.append(f"{pfad}: {ist!r} statt {regel['zahl']!r} ± {tol}")
        elif "menge" in regel:
            if not isinstance(ist, list) or sorted(ist) != sorted(regel["menge"]):
                fehler.append(f"{pfad}: {ist!r} statt Menge {regel['menge']!r}")
        else:
            fehler.append(f"{pfad}: Vergleichsregel {sorted(regel)} hier nicht unterstützt")
    return fehler
