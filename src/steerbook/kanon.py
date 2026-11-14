# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Kanonisches JSON, Hashes und base64url, damit Nachweise und Signaturen reproduzierbar sind."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
from typing import Any


def kanonisch(obj: Any) -> bytes:
    """Sortierte Schlüssel, keine Leerzeichen, UTF-8, kein NaN."""
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def sha256_hex(daten: bytes) -> str:
    return hashlib.sha256(daten).hexdigest()


def sha256_datei(pfad) -> str:
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def verweis(salz: bytes, wert: str) -> str:
    """Gesalzener Verweis (HMAC-SHA256, 128 Bit): gleich für Gleiches, ohne Salz nicht umkehrbar."""
    # surrogatepass: ein Protokoll darf ein loses Ersatzzeichen (`\\ud800`) enthalten; es wird
    # wie jedes andere Zeichen gesalzen statt den Leser abstürzen zu lassen.
    return hmac.new(salz, wert.encode("utf-8", "surrogatepass"), hashlib.sha256).hexdigest()[:32]


def b64url(daten: bytes) -> str:
    return base64.urlsafe_b64encode(daten).rstrip(b"=").decode("ascii")


_B64URL = re.compile(r"[A-Za-z0-9_-]*")


def b64url_dekodieren(text: str) -> bytes:
    """Streng nach RFC 7515 § 2: nur das Alphabet, keine Auffüllung, kanonische Restbits. Sonst
    gäbe es für dieselben Bytes mehrere gültige Schreibweisen (Python übergeht Fremdzeichen)."""
    if not isinstance(text, str) or not _B64URL.fullmatch(text) or len(text) % 4 == 1:
        raise ValueError("kein base64url ohne Auffüllung")
    daten = base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
    if b64url(daten) != text:
        raise ValueError("base64url nicht kanonisch (Restbits ungleich null)")
    return daten
