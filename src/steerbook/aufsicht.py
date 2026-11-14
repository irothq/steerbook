# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Aufsichtsnachweis: nach öffentlichen Regeln (`regeln/aufsicht-v0.1.yaml`) aus dem Steerbook
abgeleitet. Keine Prüfung, kein Kurs, kein Personenverzeichnis, kein Abnahmeprotokoll.

Alles wird mit ganzen Zahlen verglichen (Sekunden, Promille), damit Ausstellen und Nachrechnen
beim Prüfen exakt dasselbe ergeben.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import cache
from importlib import resources

import yaml

from .ausstellen import (
    HINWEIS,
    AusstellFehler,
    achievement_bauen,
    belege_aus,
    entdoppeln,
    gepruefte_records,
    jwt_signieren,
    nachweis_bauen,
    zehntel,
)
from .kanon import kanonisch, sha256_hex

REGELN = "aufsicht-v0.1.yaml"


@cache
def regeln() -> dict:
    return yaml.safe_load(resources.files("steerbook.regeln").joinpath(REGELN).read_text("utf-8"))


def aufsicht_kriterien_id() -> str:
    return f"urn:steerbook:regeln:aufsicht-v0.1:{sha256_hex(kanonisch(regeln()))[:32]}"


def _zeit(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


@dataclass(frozen=True)
class Bewertung:
    stufe: int
    messung: dict[str, int]          # ganze Zahlen: sekunden, promille …
    fehlt_fuer_naechste: list[str]   # «sitzungen 3/20» …
    records: list[dict]


def im_zeitraum(records: list[dict], jetzt: datetime) -> list[dict]:
    beginn = jetzt - timedelta(days=regeln()["zeitraum_tage"])
    return [r for r in entdoppeln(records) if beginn <= _zeit(r["ended"]) <= jetzt]


def messen(records: list[dict]) -> dict[str, int]:
    auftraege = sum(r["human"]["prompts"] for r in records)
    eingriffe = sum(r["human"]["interventions"] + r["human"]["rejections"]
                    + r["human"]["takeovers"] for r in records)
    return {
        "sitzungen": len(records),
        "tage": len({r["started"][:10] for r in records}),
        "aktive_sekunden": sum(r["active_seconds"] for r in records),
        "auftraege": auftraege,
        "eingriffe": eingriffe,
        "modelle": len({m for r in records for m in r["models"]}),
    }


def _erreicht(m: dict[str, int], mindest: dict) -> list[str]:
    """Leere Liste = alle Mindestwerte erreicht; sonst die fehlenden mit Ist/Soll."""
    fehlt = []
    for k in ("sitzungen", "tage", "auftraege", "eingriffe", "modelle"):
        if m[k] < mindest[k]:
            fehlt.append(f"{k} {m[k]}/{mindest[k]}")
    if m["aktive_sekunden"] < mindest["aktive_stunden"] * 3600:
        fehlt.append(f"aktive_stunden {zehntel(m['aktive_sekunden'], 3600)}/"
                     f"{mindest['aktive_stunden']}")
    # eingriffe / auftraege ≥ promille / 1000, ohne Division
    if m["eingriffe"] * 1000 < mindest["eingriffsquote_promille"] * m["auftraege"] or (
            m["auftraege"] == 0):
        ist = zehntel(m["eingriffe"] * 100, m["auftraege"])
        fehlt.append(f"eingriffsquote {ist} %/{zehntel(mindest['eingriffsquote_promille'], 10)} %")
    return fehlt


def bewerten(records: list[dict], jetzt: datetime) -> Bewertung:
    """Höchste Stufe, deren Mindestwerte alle erreicht sind (Stufen bauen aufeinander auf)."""
    rs = im_zeitraum(records, jetzt)
    m = messen(rs)
    stufe, fehlt = 0, []
    for s in sorted(regeln()["stufen"], key=lambda s: s["stufe"]):
        fehlt = _erreicht(m, s["mindestens"])
        if fehlt:
            break
        stufe = s["stufe"]
    else:
        fehlt = []
    return Bewertung(stufe, m, fehlt, rs)


ERGEBNISSE = [
    {"id": "stufe", "name": "Stufe", "art": "PerformanceLevel"},
    {"id": "sitzungen", "name": "Sitzungen im Zeitraum", "art": "RawScore"},
    {"id": "tage", "name": "Verschiedene Tage", "art": "RawScore"},
    {"id": "aktive_stunden", "name": "Aktive Stunden", "art": "RawScore"},
    {"id": "auftraege", "name": "Aufträge der Person", "art": "RawScore"},
    {"id": "eingriffe", "name": "Eingriffe (unterbrochen, eingegriffen, abgelehnt, übernommen)",
     "art": "RawScore"},
    {"id": "eingriffsquote", "name": "Eingriffe je 100 Aufträge", "art": "Percent"},
    {"id": "modelle", "name": "Verschiedene Modelle", "art": "RawScore"},
]


def ergebnis_werte(b: Bewertung) -> dict[str, str]:
    m = b.messung
    return {
        "stufe": str(b.stufe),
        "sitzungen": str(m["sitzungen"]),
        "tage": str(m["tage"]),
        "aktive_stunden": zehntel(m["aktive_sekunden"], 3600),
        "auftraege": str(m["auftraege"]),
        "eingriffe": str(m["eingriffe"]),
        "eingriffsquote": zehntel(m["eingriffe"] * 100, m["auftraege"]),
        "modelle": str(m["modelle"]),
    }


def aufsicht_ausstellen(records: list[dict], wallet, jetzt: datetime, domain: str | None = None,
                        status: dict | Callable[[], dict] | None = None
                        ) -> tuple[dict, str, Bewertung]:
    """→ (Nachweis, VC-JWT, Bewertung). Ohne Stufe 1: AusstellFehler mit dem, was fehlt."""
    b = bewerten(gepruefte_records(records, wallet, domain), jetzt)
    if b.stufe == 0:
        raise AusstellFehler("Stufe 1 nicht erreicht: " + ", ".join(b.fehlt_fuer_naechste))
    if callable(status):
        status = status()
    r = regeln()
    stufen = "; ".join(
        f"Stufe {s['stufe']}: " + ", ".join(f"{k} ≥ {v}" for k, v in s["mindestens"].items())
        for s in r["stufen"]
    )
    kriterien = (
        f"Regelwerk steerbook/regelwerk-aufsicht/v0.1, Zeitraum {r['zeitraum_tage']} Tage vor "
        f"Ausstellung. Messgrößen: "
        + "; ".join(f"{k} = {v}" for k, v in r["messgroessen"].items())
        + f". Mindestwerte: {stufen}. " + r["hinweis"]
    )
    name = next(s["name"] for s in r["stufen"] if s["stufe"] == b.stufe)
    achievement = achievement_bauen(
        "Aufsichtsnachweis", name,
        "In welchem Umfang die Person KI-Agenten nachweisbar beaufsichtigt hat, abgeleitet aus "
        "ihrem Steerbook. " + HINWEIS, kriterien, aufsicht_kriterien_id(), ERGEBNISSE, domain,
    )
    von = b.records[0]["started"]
    bis = max(x["ended"] for x in b.records)
    nachweis = nachweis_bauen(
        wallet=wallet, achievement=achievement, ergebnisse=ergebnis_werte(b),
        belege=belege_aus(b.records), name=f"{name} ({von[:10]} bis {bis[:10]})", von=von,
        bis=bis, jetzt=jetzt, status=status,
    )
    return nachweis, jwt_signieren(nachweis, wallet), b
