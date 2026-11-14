# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Sitzungsnachweise signieren und prüfen (abgetrenntes JWS über den kanonischen Inhalt)."""

from __future__ import annotations

from .jws import SignaturFehler, abgetrennt_pruefen, abgetrennt_signieren
from .kanon import kanonisch
from .validieren import Befund, pruefe_record

BEWEIS_TYP = "steerbook/jws-detached/v1"


def _ohne_beweis(record: dict) -> bytes:
    return kanonisch({k: v for k, v in record.items() if k != "proof"})


def record_signieren(record: dict, wallet) -> dict:
    neu = {k: v for k, v in record.items() if k != "proof"}
    neu["proof"] = {
        "type": BEWEIS_TYP,
        "kid": wallet.kid,
        "jws": abgetrennt_signieren(_ohne_beweis(neu), wallet.schluessel, wallet.kid),
    }
    return neu


def record_pruefen(record, kid: str | None = None) -> list[Befund]:
    """Schema, Inhaltsregeln und Signatur. `kid`: nur Nachweise dieses Schlüssels gelten."""
    befunde = pruefe_record(record)
    if befunde:
        return befunde
    beweis = record.get("proof")
    if not beweis:
        return [Befund("/proof", "fehlt")]
    if kid is not None and beweis["kid"] != kid:
        return [Befund("/proof/kid", "anderer Schlüssel als erwartet")]
    try:
        kopf = abgetrennt_pruefen(beweis["jws"], _ohne_beweis(record))
    except SignaturFehler as e:
        return [Befund("/proof/jws", str(e))]
    if kopf.get("kid") != beweis["kid"]:
        return [Befund("/proof/kid", "passt nicht zum kid im JWS")]
    return []
