# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Steerbook- und Aufsichtsnachweise prüfen, ohne Konto und ohne Netz.

Geprüft werden Signatur (did:jwk), Claims nach OB 3.0 § 8.2.4, Form, Gültigkeitszeitraum,
bekanntes Regelwerk, Stimmigkeit der Zahlen, optional Widerruf (Statusliste als Datei) und
Reproduzierbarkeit (Sitzungsnachweise + Protokolle).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from .jws import SignaturFehler, kompakt_pruefen
from .kanon import sha256_datei

OK, WARNUNG, FEHLER = "ok", "warnung", "fehler"
CLAIMS = ("iss", "jti", "nbf", "exp", "sub")
VC2 = "https://www.w3.org/ns/credentials/v2"
# Obergrenze für einen Nachweis (Zeichen des JWT): ~20 000 Belege. Schützt Prüfer vor Riesendateien.
MAX_ZEICHEN = 8_000_000


@dataclass
class Bericht:
    befunde: list[tuple[str, str, str]] = field(default_factory=list)  # (stufe, thema, text)
    nachweis: dict | None = None
    werte: dict[str, str] = field(default_factory=dict)

    def add(self, stufe: str, thema: str, text: str) -> None:
        self.befunde.append((stufe, thema, text))

    @property
    def gueltig(self) -> bool:
        return self.nachweis is not None and not any(s == FEHLER for s, _, _ in self.befunde)

    def zeilen(self) -> list[str]:
        kopf = "GÜLTIG" if self.gueltig else "UNGÜLTIG"
        z = [kopf]
        if self.nachweis:
            z.append(f"  {self.nachweis.get('name', '')}")
        z += [f"  [{s}] {t}: {x}" for s, t, x in self.befunde]
        if self.werte:
            z.append("  Werte: " + ", ".join(f"{k}={v}" for k, v in self.werte.items()))
        return z


def _zeit(text) -> datetime | None:
    try:
        return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    except (TypeError, ValueError):
        return None


def bekannte_regelwerke() -> dict[str, str]:
    """Kriterien-ID → Name, für die Regelwerke dieser Version."""
    from .aufsicht import aufsicht_kriterien_id
    from .ausstellen import kennzahlen_kriterien_id

    return {kennzahlen_kriterien_id(): "Kennzahlen v0.1", aufsicht_kriterien_id(): "Aufsicht v0.1"}


def _dict(wert) -> dict:
    return wert if isinstance(wert, dict) else {}


def _liste(wert) -> list:
    return wert if isinstance(wert, list) else []


def _text(wert) -> str | None:
    return wert if isinstance(wert, str) else None


def _aussteller(n: dict) -> str | None:
    i = n.get("issuer")
    return _text(_dict(i).get("id") if isinstance(i, dict) else i)


# Gleiche Reihenfolge und Befunde wie der Prüfkern in web/pruefer.html (tests prüfen das).
def _form(b: Bericht, n: dict) -> None:
    typen = n.get("type")
    if not (isinstance(typen, list) and "VerifiableCredential" in typen and (
            "OpenBadgeCredential" in typen or "AchievementCredential" in typen)):
        b.add(FEHLER, "Form", "kein OpenBadgeCredential")
    kontext = n.get("@context")
    if not (isinstance(kontext, list) and kontext and kontext[0] == VC2):
        b.add(FEHLER, "Form", "@context ist nicht VC 2.0")
    for feld in ("id", "issuer", "validFrom", "credentialSubject"):
        if feld not in n:
            b.add(FEHLER, "Form", f"{feld} fehlt")
    if "credentialSubject" in n and not isinstance(n["credentialSubject"], dict):
        b.add(FEHLER, "Form", "credentialSubject ist kein Objekt")
    if "issuer" in n and _aussteller(n) is None:
        b.add(FEHLER, "Form", "issuer ohne id")


def _claims(b: Bericht, kopf: dict, nl: dict, n: dict) -> None:
    aussteller = _aussteller(n)
    if str(kopf.get("kid", "")).partition("#")[0] != aussteller:
        b.add(FEHLER, "Signatur", "Schlüssel gehört nicht der Ausstellerin (kid ≠ issuer)")
    soll = {"iss": aussteller, "jti": n.get("id"), "sub": n["credentialSubject"].get("id")}
    for c, w in soll.items():
        if not isinstance(w, str) or nl.get(c) != w:
            b.add(FEHLER, "Claims", f"{c} passt nicht zum Nachweis")
    for c, feld in (("nbf", "validFrom"), ("exp", "validUntil")):
        t = _zeit(n.get(feld))
        wert = nl.get(c)
        zahl = isinstance(wert, (int, float)) and not isinstance(wert, bool)
        if feld in n and (t is None or not zahl or wert != int(t.timestamp())):
            b.add(FEHLER, "Claims", f"{c} passt nicht zu {feld}")


def _zeitraum(b: Bericht, n: dict, jetzt: datetime) -> None:
    von, bis = _zeit(n.get("validFrom")), _zeit(n.get("validUntil"))
    if von is None:
        b.add(FEHLER, "Gültigkeit", "validFrom nicht lesbar")
    elif "validUntil" in n and bis is None:
        b.add(FEHLER, "Gültigkeit", "validUntil nicht lesbar")
    elif jetzt < von:
        b.add(FEHLER, "Gültigkeit", f"erst ab {n['validFrom']} gültig")
    elif bis is not None and jetzt > bis:
        b.add(FEHLER, "Gültigkeit", f"abgelaufen am {n['validUntil']}")
    else:
        b.add(OK, "Gültigkeit", f"{n['validFrom']} bis {n.get('validUntil', 'offen')}")


def _inhalt(b: Bericht, n: dict) -> None:
    s = n["credentialSubject"]
    a = _dict(s.get("achievement"))
    kid = _text(_dict(a.get("criteria")).get("id"))
    name = bekannte_regelwerke().get(kid) if kid else None
    if name:
        b.add(OK, "Regelwerk", name)
    else:
        b.add(WARNUNG, "Regelwerk", f"unbekannt ({kid or '?'}); Zahlen nicht einzuordnen")
    beschreibungen = {d["id"] for d in _liste(a.get("resultDescription"))
                      if isinstance(d, dict) and isinstance(d.get("id"), str)}
    ergebnisse = s.get("result")
    ergebnisse = [ergebnisse] if isinstance(ergebnisse, dict) else _liste(ergebnisse)
    for e in ergebnisse:
        rd = _text(_dict(e).get("resultDescription"))
        if rd is None or rd not in beschreibungen:
            b.add(FEHLER, "Zahlen", f"Ergebnis ohne Beschreibung: {rd or '?'}")
        elif not isinstance(e.get("value"), str):
            b.add(FEHLER, "Zahlen", f"Ergebnis ohne Textwert: {rd}")
        else:
            b.werte[rd.rsplit("#", 1)[-1]] = e["value"]
    belege = n.get("evidence")
    belege = [belege] if isinstance(belege, dict) else _liste(belege)
    if "sitzungen" in b.werte and b.werte["sitzungen"] != str(len(belege)):
        b.add(FEHLER, "Zahlen", "Zahl der Sitzungen ≠ Zahl der Belege")
    if _text(s.get("id")) is not None and s.get("id") == _aussteller(n):
        b.add(WARNUNG, "Aussteller", "selbst ausgestellt: Zahlen von der Person, nicht von Dritten")


def _status(b: Bericht, n: dict, statusliste: str | None, aussteller: str) -> None:
    from .statusliste import bit

    st = n.get("credentialStatus")
    if st is None:
        b.add(OK, "Widerruf", "kein Statuseintrag (nicht widerrufbar)")
        return
    if not isinstance(st, dict) or not isinstance(st.get("statusListCredential"), str) or (
            not isinstance(st.get("statusListIndex"), str)
            or not re.fullmatch(r"[0-9]{1,7}", st["statusListIndex"])):
        b.add(FEHLER, "Widerruf", "Statuseintrag unlesbar")
        return
    if statusliste is None:
        b.add(WARNUNG, "Widerruf", f"nicht geprüft: Statusliste {st['statusListCredential']} "
                                   "nicht übergeben")
        return
    try:
        kopf, liste = kompakt_pruefen(statusliste)
    except SignaturFehler as e:
        b.add(FEHLER, "Widerruf", f"Statusliste: {e}")
        return
    liste = _dict(liste)
    kodiert = _text(_dict(liste.get("credentialSubject")).get("encodedList"))
    if liste.get("iss") != aussteller or str(kopf.get("kid", "")).partition("#")[0] != aussteller:
        b.add(FEHLER, "Widerruf", "Statusliste von anderer Ausstellerin")
    elif liste.get("id") != st["statusListCredential"]:
        b.add(FEHLER, "Widerruf", "falsche Statusliste")
    elif kodiert is None:
        b.add(FEHLER, "Widerruf", "Statusliste: encodedList fehlt")
    else:
        try:
            widerrufen = bit(kodiert, int(st["statusListIndex"]))
        except (ValueError, OSError, EOFError) as e:
            b.add(FEHLER, "Widerruf", f"Statusliste: {e}")
            return
        if widerrufen:
            b.add(FEHLER, "Widerruf", "WIDERRUFEN")
        else:
            b.add(OK, "Widerruf", "nicht widerrufen")


def _vergleichbar(record: dict) -> dict:
    """Ohne die salzabhängigen Felder: so lässt sich ohne Salz nachrechnen."""
    return {k: v for k, v in record.items()
            if k not in ("id", "proof", "session_ref", "project_ref", "domain")}


def _reproduzieren(b: Bericht, n: dict, records: list[dict], protokolle: Path | None,
                   aussteller: str) -> None:
    from .ausstellen import entdoppeln, summen
    from .beweis import record_pruefen
    from .extrakt import aus_claude_code

    nach_id = {r.get("id"): r for r in records}
    belege = [e.get("id") for e in n.get("evidence") or []]
    fehlend = [i for i in belege if i not in nach_id]
    if fehlend:
        b.add(FEHLER, "Belege", f"{len(fehlend)} von {len(belege)} Sitzungsnachweisen fehlen")
        return
    benutzt = [nach_id[i] for i in belege]
    for r in benutzt:
        befunde = record_pruefen(r, kid=aussteller + "#0")
        if befunde:
            b.add(FEHLER, "Belege", f"{r['id']}: {befunde[0]}")
            return
    art = n["credentialSubject"]["achievement"].get("achievementType")
    soll = None
    if art == "ext:Steerbook":
        soll = summen(entdoppeln(benutzt))
    elif art == "ext:Aufsichtsnachweis":
        from .aufsicht import bewerten, ergebnis_werte

        soll = ergebnis_werte(bewerten(benutzt, _zeit(n["validFrom"])))
    if soll is not None:
        if soll != b.werte:
            abw = sorted(k for k in soll if soll[k] != b.werte.get(k))
            b.add(FEHLER, "Belege", f"Zahlen passen nicht zu den Belegen: {', '.join(abw)}")
            return
    b.add(OK, "Belege", f"{len(benutzt)} Sitzungsnachweise signiert und stimmig")
    if protokolle is None:
        return
    # Auch Unterordner: Claude Code legt sie als <Ordner>/<Projekt>/<uuid>.jsonl ab. Was sich nicht
    # lesen lässt, kann nichts belegen und hält die Prüfung nicht auf.
    nach_hash = {}
    for p in sorted(protokolle.rglob("*.jsonl")):
        try:
            nach_hash[sha256_datei(p)] = p
        except OSError:
            continue
    ohne, abweichend = 0, 0
    for r in benutzt:
        pfad = nach_hash.get(r["transcript"]["sha256"])
        if pfad is None:
            ohne += 1
        elif _vergleichbar(aus_claude_code(pfad, b"\x00" * 32)) != _vergleichbar(r):
            abweichend += 1
    if abweichend:
        b.add(FEHLER, "Reproduzierbar", f"nein: {abweichend} Sitzungen zählen anders")
    elif ohne:
        b.add(WARNUNG, "Reproduzierbar", f"{len(benutzt) - ohne} ja, {ohne} ohne Protokoll")
    else:
        b.add(OK, "Reproduzierbar", f"ja: alle {len(benutzt)} Sitzungen nachgezählt")


def pruefseite() -> str:
    """Die Prüfseite (eine HTML-Datei, ohne Netz) mit den Regelwerken dieser Version."""
    import json
    from importlib import resources

    vorlage = resources.files("steerbook.web").joinpath("pruefer.html").read_text("utf-8")
    marken = {
        "/*REGELWERKE*/{}": json.dumps(bekannte_regelwerke(), ensure_ascii=False, sort_keys=True),
        "/*MAX_ZEICHEN*/0": str(MAX_ZEICHEN),
    }
    for marke, wert in marken.items():
        if vorlage.count(marke) != 1:
            raise ValueError(f"Vorlage der Prüfseite ohne Marke {marke}")
        vorlage = vorlage.replace(marke, wert)
    return vorlage


def nachweis_pruefen(jwt: str, jetzt: datetime | None = None, statusliste: str | None = None,
                     records: list[dict] | None = None, protokolle: Path | None = None) -> Bericht:
    b = Bericht()
    if len(jwt) > MAX_ZEICHEN:
        b.add(FEHLER, "Größe", f"Nachweis länger als {MAX_ZEICHEN} Zeichen")
        return b
    try:
        kopf, nutzlast = kompakt_pruefen(jwt)
    except SignaturFehler as e:
        b.add(FEHLER, "Signatur", str(e))
        return b
    b.add(OK, "Signatur", "RS256, Schlüssel aus did:jwk")
    if not isinstance(nutzlast, dict):
        b.add(FEHLER, "Form", "Nutzlast ist kein Objekt")
        return b
    n = {k: v for k, v in nutzlast.items() if k not in CLAIMS}
    b.nachweis = n
    _form(b, n)
    if any(s == FEHLER for s, _, _ in b.befunde):
        return b
    _claims(b, kopf, nutzlast, n)
    _zeitraum(b, n, jetzt or datetime.now(UTC))
    _inhalt(b, n)
    aussteller = _aussteller(n)
    _status(b, n, statusliste, aussteller)
    if records is not None:
        _reproduzieren(b, n, records, protokolle, aussteller)
    return b
