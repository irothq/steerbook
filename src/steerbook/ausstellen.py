# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Steerbook-Nachweis als Open Badges 3.0 `OpenBadgeCredential`, gesichert als VC-JWT (RS256).

Selbst ausgestellt: Ausstellerin und Inhaberin sind dieselbe Person (`did:jwk` ihrer Wallet).
Gezählt werden nur geprüfte Sitzungsnachweise mit dem Schlüssel derselben Wallet.
"""

from __future__ import annotations

import json
import re
import uuid
from collections.abc import Callable
from datetime import datetime, timedelta
from functools import cache
from importlib import resources

from .beweis import record_pruefen
from .jws import kompakt_signieren
from .kanon import kanonisch, sha256_hex

KONTEXT = [
    "https://www.w3.org/ns/credentials/v2",
    "https://purl.imsglobal.org/spec/ob/v3p0/context-3.0.3.json",
]
OB3_SCHEMA = (
    "https://purl.imsglobal.org/spec/ob/v3p0/schema/json/ob_v3p0_achievementcredential_schema.json"
)
GUELTIG_TAGE = 365
HINWEIS = (
    "Selbst ausgestellt. Die Zahlen sind aus den Sitzungsprotokollen der Person reproduzierbar, "
    "aber nicht von Dritten bestätigt. Keine Zertifizierung, kein Nachweis nach Art. 14 KI-VO."
)


class AusstellFehler(ValueError):
    pass


@cache
def kennzahlen() -> dict:
    text = resources.files("steerbook.regeln").joinpath("kennzahlen-v0.1.json").read_bytes()
    return json.loads(text)


def kennzahlen_hash() -> str:
    return sha256_hex(kanonisch(kennzahlen()))


def kennzahlen_kriterien_id() -> str:
    return f"urn:steerbook:regeln:kennzahlen-v0.1:{kennzahlen_hash()[:32]}"


def _zeit(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def zehntel(zaehler: int, nenner: int) -> str:
    """zaehler / nenner auf eine Nachkommastelle, kaufmännisch, nur mit ganzen Zahlen."""
    if nenner <= 0:
        return "0.0"
    z = (zaehler * 20 + nenner) // (2 * nenner)  # round(zaehler * 10 / nenner), halbe aufwärts
    return f"{z // 10}.{z % 10}"


def entdoppeln(records: list[dict]) -> list[dict]:
    """Je Sitzung (session_ref) der Nachweis mit den meisten Zeilen; bei Gleichstand der mit der
    kleineren ID, damit das Ergebnis nicht von der Reihenfolge abhängt."""
    beste: dict[str, dict] = {}
    for r in sorted(records, key=lambda r: (-r["transcript"]["lines"], r["id"])):
        beste.setdefault(r["session_ref"], r)
    return sorted(beste.values(), key=lambda r: (r["started"], r["id"]))


def summen(records: list[dict]) -> dict[str, str]:
    s = lambda teil, feld: sum(r[teil][feld] for r in records)  # noqa: E731
    sek = sum(r["active_seconds"] for r in records)
    werte = {
        "sitzungen": len(records),
        "aktive_stunden": zehntel(sek, 3600),
        "auftraege": s("human", "prompts"),
        "eingriffe": s("human", "interventions"),
        "unterbrechungen": s("human", "interruptions"),
        "ablehnungen": s("human", "rejections"),
        "korrekturen": s("human", "corrections"),
        "uebernahmen": s("human", "takeovers"),
        "werkzeugaufrufe": s("agent", "tool_calls"),
        "testlaeufe": s("outcome", "test_runs"),
        "commits": s("outcome", "commits"),
        "werkzeuge": len({r["tool"]["name"] for r in records}),
        "modelle": len({m for r in records for m in r["models"]}),
    }
    werte["korrekturquote"] = zehntel(werte["korrekturen"] * 100, werte["auftraege"])
    werte["ablehnungsquote"] = zehntel(werte["ablehnungen"] * 100, werte["werkzeugaufrufe"])
    werte["eingriffe_je_stunde"] = zehntel(werte["eingriffe"] * 3600, sek)
    return {k: str(v) for k, v in werte.items()}


def achievement_id(art: str, domain: str | None) -> str:
    return f"urn:steerbook:achievement:{art}:v0.1" + (
        f":{sha256_hex(domain.encode())[:16]}" if domain else "")


def ergebnis_beschreibungen(aid: str, eintraege: list[dict]) -> list[dict]:
    return [{"id": f"{aid}#{z['id']}", "type": ["ResultDescription"], "name": z["name"],
             "resultType": z["art"]} for z in eintraege]


def achievement_bauen(art: str, name: str, beschreibung: str, kriterien: str,
                      kriterien_id: str, eintraege: list[dict], domain: str | None) -> dict:
    aid = achievement_id(art, domain)
    a = {
        "id": aid,
        "type": ["Achievement"],
        "achievementType": f"ext:{art}",
        "name": name,
        "description": beschreibung,
        "criteria": {"id": kriterien_id, "narrative": kriterien},
        "inLanguage": "de",
        "resultDescription": ergebnis_beschreibungen(aid, eintraege),
    }
    if domain:
        a["alignment"] = [{"type": ["Alignment"], "targetName": "ESCO", "targetUrl": domain,
                           "targetType": "ext:ESCO"}]
    return a


def nachweis_bauen(*, wallet, achievement: dict, ergebnisse: dict[str, str], belege: list[dict],
                   name: str, von: str, bis: str, jetzt: datetime,
                   status: dict | None = None) -> dict:
    """OpenBadgeCredential (ungesichert). `ergebnisse`: ResultDescription-ID-Endung → Wert."""
    basis = {"did": wallet.did, "a": achievement["id"], "belege": [b["id"] for b in belege],
             "jetzt": _zeit(jetzt), "ergebnisse": ergebnisse}
    nachweis = {
        "@context": KONTEXT,
        "id": "urn:uuid:" + str(uuid.UUID(bytes=bytes.fromhex(sha256_hex(kanonisch(basis))[:32]),
                                          version=4)),
        "type": ["VerifiableCredential", "OpenBadgeCredential"],
        "issuer": {"id": wallet.did, "type": ["Profile"], "name": "Steerbook (selbst ausgestellt)"},
        "validFrom": _zeit(jetzt),
        "validUntil": _zeit(jetzt + timedelta(days=GUELTIG_TAGE)),
        "name": name,
        "description": HINWEIS,
        "credentialSubject": {
            "id": wallet.did,
            "type": ["AchievementSubject"],
            "activityStartDate": von,
            "activityEndDate": bis,
            "achievement": achievement,
            "result": [
                {"type": ["Result"], "resultDescription": f"{achievement['id']}#{k}", "value": v}
                for k, v in ergebnisse.items()
            ],
        },
        "evidence": belege,
        "credentialSchema": [{"id": OB3_SCHEMA, "type": "1EdTechJsonSchemaValidator2019"}],
    }
    if status:
        nachweis["credentialStatus"] = status
    return nachweis


def jwt_signieren(nachweis: dict, wallet) -> str:
    """OB 3.0 § 8.2.4: Nutzlast = Nachweis + iss, jti, nbf, sub (+ exp bei validUntil)."""
    def numerisch(text: str) -> int:
        return int(datetime.strptime(text, "%Y-%m-%dT%H:%M:%S%z").timestamp())

    nutzlast = dict(nachweis)
    nutzlast.update({
        "iss": nachweis["issuer"]["id"], "jti": nachweis["id"],
        "nbf": numerisch(nachweis["validFrom"].replace("Z", "+0000")),
        "sub": nachweis["credentialSubject"]["id"],
    })
    if "validUntil" in nachweis:
        nutzlast["exp"] = numerisch(nachweis["validUntil"].replace("Z", "+0000"))
    return kompakt_signieren(nutzlast, wallet.schluessel, wallet.kid)


def _tag(wert: str | None, name: str) -> str | None:
    if wert is None:
        return None
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", wert):
            raise ValueError
        return datetime.strptime(wert, "%Y-%m-%d").date().isoformat()
    except (ValueError, TypeError):
        raise AusstellFehler(
            f"{name}: kein gültiges Datum «{wert}» (erwartet JJJJ-MM-TT, etwa 2026-03-31)"
        ) from None


def gepruefte_records(records: list[dict], wallet, domain: str | None = None,
                      von: str | None = None, bis: str | None = None) -> list[dict]:
    """Alle mit dem Schlüssel dieser Wallet signiert und gültig, sonst AusstellFehler; dann nach
    Fachgebiet und Zeitraum gefiltert und je Sitzung entdoppelt. Zeitraum: Kalendertag (UTC) des
    Beginns einer Sitzung, `von` und `bis` zählen mit."""
    von, bis = _tag(von, "--von"), _tag(bis, "--bis")
    if von and bis and von > bis:
        raise AusstellFehler(f"Zeitraum: --von {von} liegt nach --bis {bis}")
    for r in records:
        befunde = record_pruefen(r, kid=wallet.kid)
        if befunde:
            raise AusstellFehler(f"{r.get('id', '?')}: {befunde[0]}")
    if domain:
        records = [r for r in records if r.get("domain") == domain]
    if von or bis:
        records = [r for r in records if (not von or r["started"][:10] >= von)
                   and (not bis or r["started"][:10] <= bis)]
    records = entdoppeln(records)
    if not records:
        raise AusstellFehler(
            "keine Sitzungsnachweise" + (f" für {domain}" if domain else "")
            + (f" im Zeitraum {von or '…'} bis {bis or '…'}" if von or bis else ""))
    return records


def belege_aus(records: list[dict]) -> list[dict]:
    return [
        {"id": r["id"], "type": ["Evidence"], "name": "Steerbook-Sitzungsnachweis",
         "genre": "steerbook/record/v0.1",
         "description": f"transcript.sha256 {r['transcript']['sha256']}; "
                        f"ruleset {r['extractor']['ruleset_sha256']}"}
        for r in records
    ]


def steerbook_ausstellen(records: list[dict], wallet, jetzt: datetime, domain: str | None = None,
                        status: dict | Callable[[], dict] | None = None,
                        von: str | None = None, bis: str | None = None) -> tuple[dict, str]:
    """→ (Nachweis, VC-JWT). Nicht geprüfte oder fremde Sitzungsnachweise werden abgewiesen.

    `status` darf eine Funktion sein: sie wird erst aufgerufen, wenn ausgestellt wird, damit ein
    Fehlschlag keinen Index der Statusliste verbraucht."""
    records = gepruefte_records(records, wallet, domain, von, bis)
    if callable(status):
        status = status()
    werte = summen(records)
    k = kennzahlen()
    kriterien_id = kennzahlen_kriterien_id()
    kriterien = (
        "Zusammenfassung selbst signierter Steerbook-Sitzungsnachweise (steerbook/record/v0.1). "
        "Formeln: " + "; ".join(f"{z['id']} = {z['formel']}" for z in k["kennzahlen"]) + ". "
        + k["hinweis"]
    )
    achievement = achievement_bauen(
        "Steerbook", "Steerbook: Mitarbeit in Agentensitzungen",
        "Wie viel die Person in Sitzungen mit KI-Agenten selbst entschieden, abgelehnt, "
        "unterbrochen und korrigiert hat. " + HINWEIS, kriterien, kriterien_id,
        k["kennzahlen"], domain,
    )
    von, bis = records[0]["started"], max(r["ended"] for r in records)
    nachweis = nachweis_bauen(
        wallet=wallet, achievement=achievement, ergebnisse=werte, belege=belege_aus(records),
        name=f"Steerbook {von[:10]} bis {bis[:10]}", von=von, bis=bis, jetzt=jetzt, status=status,
    )
    return nachweis, jwt_signieren(nachweis, wallet)
