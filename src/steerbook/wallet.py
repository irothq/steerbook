# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Wallet der Person: Salz für die Verweise und ein RSA-Schlüssel (RS256, OB 3.0 § 8.2.3).

Liegt in `$STEERBOOK_HOME` (Vorgabe `~/.steerbook`) als `wallet-privat.json`, nur für die Person
lesbar. Der öffentliche Schlüssel wird als `did:jwk` angegeben: ohne Server, ohne Register.
"""

from __future__ import annotations

import json
import os
import secrets
import stat
import warnings
from dataclasses import dataclass
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from .heim import heim
from .kanon import b64url, kanonisch

DATEI = "wallet-privat.json"
SCHLUESSEL_BITS = 2048  # Mindestmaß nach IMS Security Framework 1.1 § 6.1


class WalletFehler(ValueError):
    pass


def _zahl_b64(n: int) -> str:
    return b64url(n.to_bytes((n.bit_length() + 7) // 8, "big"))


def oeffentlicher_jwk(schluessel: rsa.RSAPrivateKey | rsa.RSAPublicKey) -> dict:
    pub = schluessel.public_key() if isinstance(schluessel, rsa.RSAPrivateKey) else schluessel
    zahlen = pub.public_numbers()
    return {"kty": "RSA", "n": _zahl_b64(zahlen.n), "e": _zahl_b64(zahlen.e)}


def did_jwk(jwk: dict) -> str:
    if "d" in jwk:
        raise ValueError("privater Schlüssel im JWK")
    return "did:jwk:" + b64url(kanonisch(jwk))


@dataclass(frozen=True)
class Wallet:
    salz: bytes
    schluessel: rsa.RSAPrivateKey
    ort: Path

    @property
    def jwk(self) -> dict:
        return oeffentlicher_jwk(self.schluessel)

    @property
    def did(self) -> str:
        return did_jwk(self.jwk)

    @property
    def kid(self) -> str:
        return self.did + "#0"

    @classmethod
    def anlegen(cls, ort: Path | None = None, bits: int = SCHLUESSEL_BITS) -> Wallet:
        ort = Path(ort or heim())
        ort.mkdir(parents=True, exist_ok=True, mode=0o700)
        schluessel = rsa.generate_private_key(public_exponent=65537, key_size=bits)
        inhalt = {
            "schema": "steerbook/wallet/v0.1",
            "salz_hex": secrets.token_hex(32),
            "schluessel_pem": schluessel.private_bytes(
                serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            ).decode("ascii"),
        }
        # O_EXCL: eine bestehende Wallet wird nie überschrieben.
        fd = os.open(ort / DATEI, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(inhalt, f, indent=2)
        return cls.laden(ort)

    @classmethod
    def laden(cls, ort: Path | None = None) -> Wallet:
        ort = Path(ort or heim())
        pfad = ort / DATEI
        try:
            inhalt = json.loads(pfad.read_text(encoding="utf-8"))
            if not isinstance(inhalt, dict):
                raise ValueError("kein JSON-Objekt")
            if inhalt.get("schema") != "steerbook/wallet/v0.1":
                raise ValueError("unbekanntes Wallet-Format")
            fehlt = [k for k in ("salz_hex", "schluessel_pem")
                     if not isinstance(inhalt.get(k), str)]
            if fehlt:
                raise ValueError("fehlt: " + ", ".join(fehlt))
            salz = bytes.fromhex(inhalt["salz_hex"])
            if len(salz) < 16:
                raise ValueError("salz_hex kürzer als 16 Byte")
            schluessel = serialization.load_pem_private_key(
                inhalt["schluessel_pem"].encode("ascii"), password=None
            )
            if not isinstance(schluessel, rsa.RSAPrivateKey):
                raise ValueError("Wallet-Schlüssel ist kein RSA-Schlüssel")
        except ValueError as e:  # auch JSON-, Unicode- und PEM-Fehler
            raise WalletFehler(f"Wallet {pfad} nicht lesbar: {e}") from e
        if os.name == "posix" and stat.S_IMODE(pfad.stat().st_mode) & 0o077:
            warnings.warn(f"{pfad} ist für andere lesbar (enthält den privaten Schlüssel): "
                          f"chmod 600", UserWarning, stacklevel=2)
        return cls(salz, schluessel, ort)

    @classmethod
    def oeffnen(cls, ort: Path | None = None) -> Wallet:
        ort = Path(ort or heim())
        if (ort / DATEI).exists():
            return cls.laden(ort)
        try:
            return cls.anlegen(ort)
        except FileExistsError:  # ein anderer Prozess war schneller
            return cls.laden(ort)
