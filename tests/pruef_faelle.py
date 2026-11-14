# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Prüffälle für den Prüfer (Python und Prüfseite): je Fall ein JWT, Prüfzeit, Statusliste und
das erwartete Urteil mit den erwarteten (Stufe, Thema)-Befunden. Erwartungen von Hand."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

from steerbook.ausstellen import steerbook_ausstellen
from steerbook.jws import kompakt_signieren
from steerbook.kanon import b64url_dekodieren
from steerbook.statusliste import eintrag_vergeben, liste_ausstellen, widerrufen
from steerbook.wallet import Wallet

JETZT = datetime(2026, 11, 6, 12, 0, 0, tzinfo=UTC)
URL = "https://beispiel.invalid/steerbook/status.jwt"

GRUND = [("ok", "Signatur"), ("ok", "Gültigkeit"), ("ok", "Regelwerk"),
         ("warnung", "Aussteller")]


def _nutzlast(jwt: str) -> dict:
    return json.loads(b64url_dekodieren(jwt.split(".")[1]))


def _neu(nutzlast: dict, wallet) -> str:
    return kompakt_signieren(nutzlast, wallet.schluessel, wallet.kid)


def faelle(records: list[dict], wallet, fremde_wallet, ort) -> dict[str, dict]:
    """→ Name → {jwt, jetzt, statusliste, gueltig, befunde}."""
    _, jwt = steerbook_ausstellen(records, wallet, JETZT)
    nl = _nutzlast(jwt)
    f: dict[str, dict] = {}

    def fall(name, token, gueltig, befunde, jetzt=JETZT, statusliste=None):
        f[name] = {"jwt": token, "jetzt": jetzt, "statusliste": statusliste,
                   "gueltig": gueltig, "befunde": befunde}

    fall("gueltig", jwt, True, [*GRUND, ("ok", "Widerruf")])
    kopf, rumpf, sig = jwt.split(".")
    fall("manipuliert", ".".join([kopf, rumpf[:-4] + ("AAAA" if rumpf[-4:] != "AAAA" else "BBBB"),
                                  sig]), False, [("fehler", "Signatur")])
    fall("abgelaufen", jwt, False,
         [("ok", "Signatur"), ("fehler", "Gültigkeit"), ("ok", "Regelwerk"),
          ("warnung", "Aussteller"), ("ok", "Widerruf")], jetzt=JETZT + timedelta(days=366))
    fall("zu_frueh", jwt, False,
         [("ok", "Signatur"), ("fehler", "Gültigkeit"), ("ok", "Regelwerk"),
          ("warnung", "Aussteller"), ("ok", "Widerruf")], jetzt=JETZT - timedelta(seconds=1))

    # Fremde Wallet signiert einen Nachweis, der unsere issuer.id trägt: kid ≠ issuer.
    fall("fremder_schluessel", _neu(nl, fremde_wallet), False,
         [("ok", "Signatur"), ("fehler", "Signatur"), ("ok", "Gültigkeit"), ("ok", "Regelwerk"),
          ("warnung", "Aussteller"), ("ok", "Widerruf")])

    anders = {**nl, "jti": "urn:uuid:00000000-0000-4000-8000-000000000000"}
    fall("claims_falsch", _neu(anders, wallet), False,
         [("ok", "Signatur"), ("fehler", "Claims"), ("ok", "Gültigkeit"), ("ok", "Regelwerk"),
          ("warnung", "Aussteller"), ("ok", "Widerruf")])

    # Kodierung muss streng sein (RFC 7515 § 2): fremde Zeichen und verschobene Restbits sind
    # keine zweite gültige Schreibweise derselben Signatur. Beide Prüfer urteilen gleich.
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
    fall("signatur_mit_muell", ".".join([kopf, rumpf, sig[:10] + "!!!!" + sig[10:]]), False,
         [("fehler", "Signatur")])
    letzter = alphabet[alphabet.index(sig[-1]) ^ 1]  # ändert nur ungenutzte Restbits
    fall("signatur_nicht_kanonisch", ".".join([kopf, rumpf, sig[:-1] + letzter]), False,
         [("fehler", "Signatur")])

    # Ein Schlüssel unter 2048 Bit (OB 3.0 / IMS Security Framework) gilt nicht, auch wenn die
    # Signatur rechnerisch stimmt.
    kurz = Wallet.anlegen(ort / "kurz", bits=1024)
    fall("schluessel_zu_kurz", _neu(nl, kurz), False, [("fehler", "Signatur")])

    fremd_regel = json.loads(json.dumps(nl))
    fremd_regel["credentialSubject"]["achievement"]["criteria"]["id"] = "urn:x:anderes"
    fall("regelwerk_unbekannt", _neu(fremd_regel, wallet), True,
         [("ok", "Signatur"), ("ok", "Gültigkeit"), ("warnung", "Regelwerk"),
          ("warnung", "Aussteller"), ("ok", "Widerruf")])

    weniger = json.loads(json.dumps(nl))
    weniger["evidence"] = weniger["evidence"][:1]
    fall("belege_zahl_falsch", _neu(weniger, wallet), False,
         [("ok", "Signatur"), ("ok", "Gültigkeit"), ("ok", "Regelwerk"), ("fehler", "Zahlen"),
          ("warnung", "Aussteller"), ("ok", "Widerruf")])

    kein_ob = {**nl, "type": ["VerifiableCredential"]}
    fall("kein_openbadge", _neu(kein_ob, wallet), False, [("ok", "Signatur"), ("fehler", "Form")])

    # Widerruf
    eintrag = eintrag_vergeben(ort, URL)
    _, mit_status = steerbook_ausstellen(records, wallet, JETZT, status=eintrag)
    liste_frei = liste_ausstellen(ort, wallet, JETZT)
    widerrufen(ort, int(eintrag["statusListIndex"]))
    liste_zu = liste_ausstellen(ort, wallet, JETZT)
    basis = [("ok", "Signatur"), ("ok", "Gültigkeit"), ("ok", "Regelwerk"),
             ("warnung", "Aussteller")]
    fall("status_offen", mit_status, True, [*basis, ("ok", "Widerruf")], statusliste=liste_frei)
    fall("status_widerrufen", mit_status, False, [*basis, ("fehler", "Widerruf")],
         statusliste=liste_zu)
    fall("status_ohne_liste", mit_status, True, [*basis, ("warnung", "Widerruf")])
    fremde_liste = kompakt_signieren(_nutzlast(liste_zu), fremde_wallet.schluessel,
                                     fremde_wallet.kid)
    fall("status_fremde_liste", mit_status, False, [*basis, ("fehler", "Widerruf")],
         statusliste=fremde_liste)
    fall("status_kaputte_liste", mit_status, False, [*basis, ("fehler", "Widerruf")],
         statusliste="kein.jwt.hier")
    return f
