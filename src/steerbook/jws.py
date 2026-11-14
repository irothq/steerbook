# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""JWS RS256 (RFC 7515/7518), kompakt und abgetrennt, und Auflösen von `did:jwk`.

Nur RS256: Open Badges 3.0 § 8.2.3 verlangt es als Mindestmaß; andere Verfahren schaden der
Austauschbarkeit. Kopfzeilen nur `alg`, `kid`, `typ` (OB 3.0: weitere sind nicht erlaubt).
"""

from __future__ import annotations

import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from .kanon import b64url, b64url_dekodieren, kanonisch

ERLAUBTE_KOPFFELDER = {"alg", "kid", "typ"}
MIN_BITS = 2048


class SignaturFehler(ValueError):
    pass


def did_jwk_aufloesen(kid: str) -> dict:
    """`did:jwk:<b64url(JWK)>#0` → öffentlicher JWK. Ohne Netz, ohne Register."""
    did, _, fragment = kid.partition("#")
    if not did.startswith("did:jwk:") or fragment not in ("", "0"):
        raise SignaturFehler("kid ist kein did:jwk")
    try:
        jwk = json.loads(b64url_dekodieren(did.removeprefix("did:jwk:")))
    except ValueError as e:
        raise SignaturFehler("did:jwk nicht lesbar") from e
    if not isinstance(jwk, dict) or "d" in jwk or jwk.get("kty") != "RSA":
        raise SignaturFehler("did:jwk enthält keinen öffentlichen RSA-Schlüssel")
    return jwk


def _oeffentlich(jwk: dict) -> rsa.RSAPublicKey:
    try:
        n = int.from_bytes(b64url_dekodieren(jwk["n"]), "big")
        e = int.from_bytes(b64url_dekodieren(jwk["e"]), "big")
        schluessel = rsa.RSAPublicNumbers(e, n).public_key()
    except (KeyError, ValueError) as fehler:
        raise SignaturFehler("JWK unvollständig") from fehler
    if schluessel.key_size < MIN_BITS:
        raise SignaturFehler(f"Schlüssel kürzer als {MIN_BITS} Bit")
    return schluessel


def _signatur(eingabe: bytes, schluessel: rsa.RSAPrivateKey) -> str:
    return b64url(schluessel.sign(eingabe, padding.PKCS1v15(), hashes.SHA256()))


def _kopf(kopf: dict) -> str:
    if set(kopf) - ERLAUBTE_KOPFFELDER or kopf.get("alg") != "RS256":
        raise SignaturFehler("nur RS256 mit alg/kid/typ")
    return b64url(kanonisch(kopf))


def kompakt_signieren(nutzlast: dict, schluessel: rsa.RSAPrivateKey, kid: str) -> str:
    kopf = _kopf({"alg": "RS256", "kid": kid, "typ": "JWT"})
    rumpf = b64url(kanonisch(nutzlast))
    return f"{kopf}.{rumpf}.{_signatur(f'{kopf}.{rumpf}'.encode('ascii'), schluessel)}"


def abgetrennt_signieren(nutzlast: bytes, schluessel: rsa.RSAPrivateKey, kid: str) -> str:
    """RFC 7515 Anhang F: Nutzlast nicht im JWS (`kopf..signatur`)."""
    kopf = _kopf({"alg": "RS256", "kid": kid})
    eingabe = f"{kopf}.{b64url(nutzlast)}".encode("ascii")
    return f"{kopf}..{_signatur(eingabe, schluessel)}"


def _pruefen(kopf_b64: str, rumpf_b64: str, sig_b64: str) -> dict:
    try:
        kopf = json.loads(b64url_dekodieren(kopf_b64))
        signatur = b64url_dekodieren(sig_b64)
    except ValueError as e:
        raise SignaturFehler("JWS nicht lesbar") from e
    if not isinstance(kopf, dict) or set(kopf) - ERLAUBTE_KOPFFELDER:
        raise SignaturFehler("unerlaubte Kopfzeile")
    if kopf.get("alg") != "RS256":
        raise SignaturFehler(f"Verfahren {kopf.get('alg')!r} nicht erlaubt")
    if "typ" in kopf and kopf["typ"] != "JWT":
        raise SignaturFehler("typ muss JWT sein")
    schluessel = _oeffentlich(did_jwk_aufloesen(str(kopf.get("kid", ""))))
    try:
        schluessel.verify(signatur, f"{kopf_b64}.{rumpf_b64}".encode("ascii"),
                          padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature as e:
        raise SignaturFehler("Signatur falsch") from e
    return kopf


def kompakt_pruefen(jws: str) -> tuple[dict, dict]:
    """→ (Kopf, Nutzlast) oder SignaturFehler."""
    teile = jws.strip().split(".")
    if len(teile) != 3 or not teile[1]:
        raise SignaturFehler("kein kompaktes JWS")
    kopf = _pruefen(*teile)
    try:
        nutzlast = json.loads(b64url_dekodieren(teile[1]))
    except ValueError as e:
        raise SignaturFehler("Nutzlast nicht lesbar") from e
    return kopf, nutzlast


def abgetrennt_pruefen(jws: str, nutzlast: bytes) -> dict:
    teile = jws.split(".")
    if len(teile) != 3 or teile[1]:
        raise SignaturFehler("kein abgetrenntes JWS")
    return _pruefen(teile[0], b64url(nutzlast), teile[2])
