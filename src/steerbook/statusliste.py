# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Widerruf über W3C Bitstring Status List v1.0 (Empfehlung vom 15.05.2025).

Bitfolge mindestens 16 KB (131 072 Einträge), Index 0 = linkes Bit des ersten Bytes, GZIP, dann
Multibase base64url ohne Auffüllung (Präfix `u`). Die Liste ist selbst ein signierter Nachweis.
Ohne Adresse, unter der die Person die Liste veröffentlicht, gibt es keinen Statuseintrag.
"""

from __future__ import annotations

import gzip
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from .jws import kompakt_signieren
from .kanon import b64url, b64url_dekodieren

EINTRAEGE = 131072
DATEI = "statusliste.json"


def kodieren(gesetzt: set[int], laenge: int = EINTRAEGE) -> str:
    bits = bytearray(laenge // 8)
    for i in gesetzt:
        if not 0 <= i < laenge:
            raise ValueError(f"Index {i} außerhalb der Liste")
        bits[i // 8] |= 0x80 >> (i % 8)
    return "u" + b64url(gzip.compress(bytes(bits), mtime=0))


def bit(encoded_list: str, index: int) -> bool:
    if not encoded_list.startswith("u"):
        raise ValueError("encodedList ist nicht Multibase base64url (Präfix u)")
    bits = gzip.decompress(b64url_dekodieren(encoded_list[1:]))
    if len(bits) * 8 < EINTRAEGE:
        raise ValueError("Bitfolge kürzer als 16 KB")
    if not 0 <= index < len(bits) * 8:
        raise ValueError("Index außerhalb der Liste")
    return bool(bits[index // 8] & (0x80 >> (index % 8)))


def _laden(ort: Path) -> dict:
    pfad = ort / DATEI
    if pfad.exists():
        return json.loads(pfad.read_text(encoding="utf-8"))
    return {"schema": "steerbook/statusliste/v0.1", "naechster": 0, "widerrufen": []}


def _speichern(ort: Path, stand: dict) -> None:
    ort.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = ort / (DATEI + ".tmp")
    tmp.write_text(json.dumps(stand, indent=2, sort_keys=True), encoding="utf-8")
    tmp.replace(ort / DATEI)


def eintrag_vergeben(ort: Path, url: str) -> dict:
    teile = urlsplit(url)
    if (teile.scheme != "https" or not teile.hostname or teile.fragment
            or any(c.isspace() for c in url)):
        raise ValueError("Adresse der Statusliste muss eine https-Adresse mit Rechnername sein "
                         "(ohne Leerzeichen und ohne #Teil)")
    stand = _laden(ort)
    if stand.get("url") not in (None, url):
        raise ValueError("diese Wallet nutzt schon eine andere Adresse für die Statusliste")
    stand["url"] = url
    index = stand["naechster"]
    if index >= EINTRAEGE:
        raise ValueError("Statusliste voll")
    stand["naechster"] = index + 1
    _speichern(ort, stand)
    return {"id": f"{url}#{index}", "type": "BitstringStatusListEntry",
            "statusPurpose": "revocation", "statusListIndex": str(index),
            "statusListCredential": url}


def widerrufen(ort: Path, index: int) -> None:
    stand = _laden(ort)
    if not 0 <= index < stand["naechster"]:
        raise ValueError(f"Index {index} wurde nie vergeben")
    stand["widerrufen"] = sorted(set(stand["widerrufen"]) | {index})
    _speichern(ort, stand)


def liste_ausstellen(ort: Path, wallet, jetzt: datetime) -> str:
    """Signierte BitstringStatusListCredential (VC-JWT) zum Veröffentlichen unter `url`."""
    stand = _laden(ort)
    if "url" not in stand:
        raise ValueError("noch kein Statuseintrag vergeben")
    zeit = jetzt.strftime("%Y-%m-%dT%H:%M:%SZ")
    nachweis = {
        "@context": ["https://www.w3.org/ns/credentials/v2"],
        "id": stand["url"],
        "type": ["VerifiableCredential", "BitstringStatusListCredential"],
        "issuer": wallet.did,
        "validFrom": zeit,
        "credentialSubject": {
            "id": stand["url"] + "#list", "type": "BitstringStatusList",
            "statusPurpose": "revocation", "encodedList": kodieren(set(stand["widerrufen"])),
        },
    }
    nutzlast = {**nachweis, "iss": wallet.did, "jti": stand["url"],
                "nbf": int(jetzt.timestamp()), "sub": stand["url"] + "#list"}
    return kompakt_signieren(nutzlast, wallet.schluessel, wallet.kid)
