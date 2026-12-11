# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Befehlszeile `steerbook`.

Module werden erst im Befehl geladen: der Hook `hook-sessionend` muss in Bruchteilen einer
Sekunde fertig sein und darf weder jsonschema noch cryptography laden.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__


def _heim(a) -> Path:
    from .heim import heim

    return Path(a.heim) if getattr(a, "heim", None) else heim()


def _wallet(a):
    """Wallet der Person; wird sie dabei neu angelegt, sagt das der Befehl (stderr), denn es
    entsteht eine Datei mit privatem Schlüssel."""
    from .wallet import DATEI, Wallet

    ort = _heim(a)
    neu = not (ort / DATEI).exists()
    wallet = Wallet.oeffnen(ort)
    if neu:
        print(f"Wallet angelegt: {ort / DATEI} (Salz und privater Schlüssel; nie weitergeben, "
              f"nie in ein Repository)", file=sys.stderr)
    return wallet


def _salz(a) -> bytes:
    if a.salz_hex is None:
        return _wallet(a).salz
    try:
        salz = bytes.fromhex(a.salz_hex)
    except ValueError:
        raise ValueError("Salz: nur Hex-Zeichen (0-9, a-f)") from None
    if len(salz) < 16:
        raise ValueError("Salz: mindestens 16 Byte (32 Hex-Zeichen)")
    return salz


def _text(pfad, kodierung: str = "utf-8") -> str:
    try:
        return Path(pfad).read_text(encoding=kodierung)
    except UnicodeDecodeError as e:
        raise ValueError(f"{pfad}: enthält keinen {kodierung}-Text ({e.reason})") from None


def _json_datei(pfad):
    try:
        return json.loads(_text(pfad))
    except ValueError as e:
        raise ValueError(f"{pfad}: keine gültige JSON-Datei ({e})") from None


def _ausgeben(obj) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def cmd_extract(a) -> int:
    from .extrakt import ExtraktionsFehler, aus_claude_code
    from .validieren import pruefe_record

    try:
        record = aus_claude_code(a.protokoll, _salz(a), domain=a.domain)
    except ExtraktionsFehler as e:
        print(f"FEHLER: {e}", file=sys.stderr)
        return 2
    befunde = pruefe_record(record)
    if befunde:  # etwa ein --domain, das keine ESCO-Adresse ist
        print(f"FEHLER: Nachweis ungültig: {befunde[0]}", file=sys.stderr)
        return 2
    _ausgeben(record)
    return 0


def cmd_pruefstand_adapter(a) -> int:
    """Adapter `cli` für den Prüfstand-Runner: Fall-Eingabe als JSON auf stdin, Nachweis auf stdout.

    Angenommen werden `{"eingabe": {...}, "dateien": {"transkript": "<pfad>"}}` oder die flache
    Eingabe mit `transkript` als Pfad; relative Pfade gelten ab `--basis`.
    """
    from .extrakt import aus_claude_code

    anfrage = json.load(sys.stdin)
    eingabe = anfrage.get("eingabe", anfrage)
    dateien = anfrage.get("dateien", {})
    pfad = Path(dateien.get(eingabe["transkript"], eingabe["transkript"]))
    if not pfad.is_absolute():
        pfad = Path(a.basis) / pfad
    _ausgeben(aus_claude_code(pfad, bytes.fromhex(eingabe["salz_hex"])))
    return 0


def cmd_hook_sessionend(a) -> int:
    """Nie den Sitzungsabschluss stören: jeder Fehler endet still mit 0, Grund auf stderr."""
    from .warteschlange import einreihen, im_hintergrund_abarbeiten

    ort = _heim(a)
    try:
        einreihen(sys.stdin.read(), ort)
        if not a.ohne_abarbeiten:
            im_hintergrund_abarbeiten(ort)
    except Exception as e:  # noqa: BLE001 — der Hook darf Claude Code nie blockieren
        print(f"steerbook: nicht eingereiht ({type(e).__name__})", file=sys.stderr)
    return 0


def _einstellungen(a):
    from . import haken

    pfad = Path(a.settings) if a.settings else haken.standard_pfad()
    return haken, pfad, haken.lesen(pfad)


def cmd_hook_install(a) -> int:
    haken, pfad, einst = _einstellungen(a)
    if haken.eingerichtet(einst):
        print(f"Hook schon eingerichtet in {pfad}; nichts zu tun.")
        return 0
    befehl = a.command or haken.standard_befehl()
    neu = haken.einrichten(einst, befehl)
    if not a.apply:
        print(f"Nichts geschrieben. In {pfad} käme unter hooks.{haken.EREIGNIS} dazu:\n"
              + json.dumps(haken.eintrag(befehl), indent=2, ensure_ascii=False)
              + "\nZum Eintragen: steerbook hook-install --apply")
        return 0
    sicherung = haken.schreiben(pfad, neu)
    print(f"Hook eingerichtet in {pfad}."
          + (f" Vorherige Datei: {sicherung}." if sicherung else "")
          + " Gilt für neue Sitzungen von Claude Code.")
    return 0


def cmd_hook_remove(a) -> int:
    haken, pfad, einst = _einstellungen(a)
    neu, n = haken.entfernen(einst)
    if not n:
        print(f"Hook nicht eingerichtet in {pfad}; nichts zu tun.")
        return 0
    if not a.apply:
        print(f"Nichts geschrieben. Aus {pfad} würden {n} Eintrag/Einträge entfernt. "
              f"Zum Entfernen: steerbook hook-remove --apply")
        return 0
    sicherung = haken.schreiben(pfad, neu)
    print(f"Hook aus {pfad} entfernt ({n}). Vorherige Datei: {sicherung}.")
    return 0


def cmd_abarbeiten(a) -> int:
    from .beweis import record_signieren
    from .warteschlange import abarbeiten

    heim = _heim(a)
    stand = abarbeiten(heim, signieren=record_signieren)
    _ausgeben(stand)
    if stand["fehler"]:
        print(f"FEHLER: {stand['fehler']} Einträge nicht verarbeitet, Gründe in "
              f"{heim / 'fehler.jsonl'}", file=sys.stderr)
        return 1
    return 0


def cmd_status(a) -> int:
    from .status import als_text, uebersicht

    s = uebersicht(_heim(a))
    if a.json:
        _ausgeben(s)
    else:
        print(als_text(s))
    return 0


def cmd_wallet(a) -> int:
    w = _wallet(a)
    _ausgeben({"ort": str(w.ort), "did": w.did})
    return 0


def _jetzt(a):
    from datetime import UTC, datetime

    if a.zeitpunkt:
        try:
            return datetime.strptime(a.zeitpunkt, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
        except ValueError:
            raise ValueError(f"Zeitpunkt «{a.zeitpunkt}»: erwartet JJJJ-MM-TTThh:mm:ssZ, "
                             f"etwa 2026-11-13T12:00:00Z") from None
    return datetime.now(UTC).replace(microsecond=0)


def _records(a, heim: Path) -> list[dict]:
    """Sitzungsnachweise aus `--records` (muss ein Ordner sein) oder aus `<heim>/records`."""
    if a.records:
        ordner = Path(a.records)
        if not ordner.is_dir():
            raise ValueError(f"{ordner}: kein Ordner")
    else:
        ordner = heim / "records"
    return [_json_datei(p) for p in sorted(ordner.glob("*.json"))]


def cmd_ausstellen(a) -> int:
    from .ausstellen import AusstellFehler, steerbook_ausstellen
    from .statusliste import eintrag_vergeben

    heim = _heim(a)
    jetzt = _jetzt(a)  # Eingaben zuerst prüfen, dann lesen
    wallet = _wallet(a)
    records = _records(a, heim)
    # Erst beim Ausstellen einen Index der Statusliste vergeben: ein Fehlschlag verbraucht keinen.
    status = (lambda: eintrag_vergeben(heim, a.status_url)) if a.status_url else None
    try:
        nachweis, jwt = steerbook_ausstellen(records, wallet, jetzt, domain=a.domain,
                                            status=status, von=a.von, bis=a.bis)
    except AusstellFehler as e:
        print(f"FEHLER: {e}", file=sys.stderr)
        return 2
    Path(a.ausgabe).write_text(jwt + "\n", encoding="ascii")
    if a.json:
        Path(a.json).write_text(json.dumps(nachweis, ensure_ascii=False, indent=2) + "\n",
                                encoding="utf-8")
    print(f"{a.ausgabe}: {len(nachweis['evidence'])} Sitzungen, {nachweis['name']}")
    return 0


def cmd_aufsicht(a) -> int:
    from .aufsicht import aufsicht_ausstellen
    from .ausstellen import AusstellFehler
    from .statusliste import eintrag_vergeben

    heim = _heim(a)
    jetzt = _jetzt(a)
    wallet = _wallet(a)
    records = _records(a, heim)
    status = (lambda: eintrag_vergeben(heim, a.status_url)) if a.status_url else None
    try:
        nachweis, jwt, bewertung = aufsicht_ausstellen(records, wallet, jetzt,
                                                       domain=a.domain, status=status)
    except AusstellFehler as e:
        print(f"Kein Aufsichtsnachweis: {e}")
        return 3
    Path(a.ausgabe).write_text(jwt + "\n", encoding="ascii")
    rest = ", ".join(bewertung.fehlt_fuer_naechste)
    print(f"{a.ausgabe}: {nachweis['name']}" + (f"; für die nächste Stufe fehlt: {rest}"
                                                 if rest else ""))
    return 0


def _aktuelle_sitzung(a) -> dict | None:
    """Jüngste Sitzung dieses Ordners; legt nie eine Wallet an."""
    from .trailer import passende_sitzung
    from .wallet import DATEI, Wallet

    ort = _heim(a)
    if not (ort / DATEI).exists():
        return None
    return passende_sitzung(ort, Wallet.laden(ort).salz, a.ordner or os.getcwd(), _jetzt(a),
                            a.max_alter)


def cmd_commit_trailer(a) -> int:
    """Haken `prepare-commit-msg`: hängt `Assisted-by` an; hält nie einen Commit auf."""
    import subprocess

    from .trailer import assisted_by, steerbook_trailer

    if a.quelle in ("merge", "squash"):
        return 0
    try:
        record = _aktuelle_sitzung(a)
        if record is None:
            return 0
        zeilen = [assisted_by(record)] + ([] if a.ohne_record else [steerbook_trailer(record)])
        # git setzt die Zeilen vor die Kommentarzeilen und lässt vorhandene in Ruhe
        befehl = ["git", "interpret-trailers", "--in-place", "--if-exists", "doNothing",
                  "--if-missing", "add"]
        for z in zeilen:
            befehl += ["--trailer", z]
        subprocess.run([*befehl, a.nachricht], capture_output=True, timeout=30)
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return 0


def _git_haken(a):
    from . import githaken, haken

    pfad = githaken.haken_pfad(Path(a.repo))
    return githaken, haken, pfad


def cmd_git_hook_install(a) -> int:
    githaken, haken, pfad = _git_haken(a)
    if githaken.ist_eigener(pfad):
        print(f"Git-Haken schon eingerichtet: {pfad}; nichts zu tun.")
        return 0
    if not a.apply:
        print(f"Nichts geschrieben. Es entstünde {pfad}; jeder Commit in diesem Ordner bekäme die "
              f"Zeile «Assisted-by» der letzten Sitzung (höchstens 12 Stunden alt).\n"
              f"Zum Einrichten: steerbook git-hook-install --apply")
        if pfad.exists():
            print("Achtung: dort liegt schon ein anderer Haken; er würde nicht überschrieben.")
        return 0
    githaken.einrichten(pfad, haken.steerbook_befehl())
    print(f"Git-Haken eingerichtet: {pfad}. Wirkt, wenn `git commit` in dem Ordner läuft, in dem "
          f"die Sitzung lief.")
    return 0


def cmd_git_hook_remove(a) -> int:
    githaken, _, pfad = _git_haken(a)
    if not githaken.ist_eigener(pfad):
        print(f"Git-Haken nicht eingerichtet: {pfad}; nichts zu tun.")
        return 0
    if not a.apply:
        print(f"Nichts geschrieben. {pfad} würde entfernt. Zum Entfernen: "
              f"steerbook git-hook-remove --apply")
        return 0
    githaken.entfernen(pfad)
    print(f"Git-Haken entfernt: {pfad}.")
    return 0


def cmd_trailer(a) -> int:
    from .trailer import assisted_by, steerbook_trailer, zusammenfassung
    from .validieren import pruefe_record

    if a.aktuell == bool(a.record):
        raise ValueError("entweder einen Sitzungsnachweis (Datei) oder --aktuell angeben")
    if a.aktuell:
        record = _aktuelle_sitzung(a)
        if record is None:
            print(f"keine Sitzung dieses Ordners in den letzten {a.max_alter:g} Stunden "
                  f"(Ordner: {a.ordner or os.getcwd()})", file=sys.stderr)
            return 1
    else:
        record = _json_datei(a.record)
    befunde = pruefe_record(record)
    if befunde:
        print(f"FEHLER: {befunde[0]}", file=sys.stderr)
        return 2
    if a.zusammenfassung:
        print(zusammenfassung(record))
        print()
    print(assisted_by(record))
    if not a.ohne_record:
        print(steerbook_trailer(record))
    return 0


def cmd_struktur(a) -> int:
    from .struktur import zaehlen

    pfade: list[Path] = []
    for ziel in map(Path, a.ziele):
        pfade += sorted(ziel.rglob("*.jsonl")) if ziel.is_dir() else [ziel]
    if not pfade:  # nichts geprüft darf nicht wie «keine Drift» aussehen
        print(f"FEHLER: keine Protokolle (*.jsonl) gefunden in {', '.join(a.ziele)}",
              file=sys.stderr)
        return 2
    bericht = zaehlen(pfade)
    if not a.alle_werte:
        bericht.pop("werte")
    _ausgeben(bericht)
    return 1 if bericht["kritisch_unbekannt"] else 0


def cmd_widerrufen(a) -> int:
    from .statusliste import widerrufen

    widerrufen(_heim(a), a.index)
    print(f"Index {a.index} widerrufen; Liste neu ausstellen und veröffentlichen.")
    return 0


def cmd_statusliste(a) -> int:
    from .statusliste import liste_ausstellen

    heim = _heim(a)
    jetzt = _jetzt(a)
    Path(a.ausgabe).write_text(liste_ausstellen(heim, _wallet(a), jetzt) + "\n",
                               encoding="ascii")
    print(a.ausgabe)
    return 0


def cmd_pruefen(a) -> int:
    from .pruefen import nachweis_pruefen

    jetzt = _jetzt(a)
    if a.protokolle and not Path(a.protokolle).is_dir():
        raise ValueError(f"{a.protokolle}: kein Ordner")
    nachweis = _text(a.nachweis, "ascii")
    statusliste = _text(a.statusliste, "ascii") if a.statusliste else None
    records = _records(a, Path()) if a.records else None
    bericht = nachweis_pruefen(
        nachweis, jetzt=jetzt, statusliste=statusliste,
        records=records, protokolle=Path(a.protokolle) if a.protokolle else None,
    )
    print("\n".join(bericht.zeilen()))
    return 0 if bericht.gueltig else 1


def cmd_pruefseite(a) -> int:
    from .pruefen import pruefseite

    Path(a.ausgabe).write_text(pruefseite(), encoding="utf-8")
    print(a.ausgabe)
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="steerbook", description=__doc__)
    p.add_argument("--heim", help="Ordner der Wallet (sonst $STEERBOOK_HOME oder ~/.steerbook)")
    p.add_argument("--version", action="version", version=f"steerbook {__version__}")
    sub = p.add_subparsers(dest="befehl")

    s = sub.add_parser("extract", help="Sitzungsnachweis aus einem Claude-Code-Protokoll")
    s.add_argument("protokoll")
    s.add_argument("--salz-hex", help="Salz für die Verweise (sonst das der Wallet)")
    s.add_argument("--domain", help="ESCO-URI des Fachgebiets (setzt die Person selbst)")
    s.set_defaults(f=cmd_extract)

    s = sub.add_parser("pruefstand-adapter", help="Adapter für den Prüfstand-Runner (stdin/stdout)")
    s.add_argument("--basis", default=".", help="Ordner, ab dem relative Pfade gelten")
    s.set_defaults(f=cmd_pruefstand_adapter)

    s = sub.add_parser("hook-sessionend", help="Hook für SessionEnd von Claude Code (stdin: JSON)")
    s.add_argument("--ohne-abarbeiten", action="store_true",
                   help="nur einreihen, kein Hintergrundlauf")
    s.set_defaults(f=cmd_hook_sessionend)

    s = sub.add_parser("hook-install", help="Hook in den Einstellungen von Claude Code eintragen "
                       "(ohne --apply: nur zeigen)")
    s.add_argument("--settings", help="Einstellungsdatei (sonst ~/.claude/settings.json)")
    s.add_argument("--command", help="Befehl des Hooks (sonst dieser Interpreter + steerbook)")
    s.add_argument("--apply", action="store_true", help="wirklich schreiben")
    s.set_defaults(f=cmd_hook_install)

    s = sub.add_parser("hook-remove", help="eigenen Hook aus den Einstellungen entfernen "
                       "(ohne --apply: nur zeigen)")
    s.add_argument("--settings", help="Einstellungsdatei (sonst ~/.claude/settings.json)")
    s.add_argument("--apply", action="store_true", help="wirklich schreiben")
    s.set_defaults(f=cmd_hook_remove)

    s = sub.add_parser("abarbeiten", help="Warteschlange in Sitzungsnachweise umwandeln")
    s.set_defaults(f=cmd_abarbeiten)

    s = sub.add_parser("status", help="Überblick: kommen Sitzungen an, gibt es Fehler? (nur lesen)")
    s.add_argument("--json", action="store_true", help="maschinenlesbar")
    s.set_defaults(f=cmd_status)

    s = sub.add_parser("wallet", help="Wallet anlegen oder anzeigen (did:jwk)")
    s.set_defaults(f=cmd_wallet)

    s = sub.add_parser("ausstellen", help="Steerbook-Nachweis (OB 3.0, VC-JWT) ausstellen")
    s.add_argument("-o", "--ausgabe", default="steerbook.jwt")
    s.add_argument("--json", help="zusätzlich den ungesicherten Nachweis als JSON schreiben")
    s.add_argument("--records", help="Ordner mit Sitzungsnachweisen (sonst <heim>/records)")
    s.add_argument("--domain", help="nur Sitzungen dieses ESCO-Fachgebiets")
    s.add_argument("--von", help="nur Sitzungen ab diesem Beginntag (JJJJ-MM-TT, UTC, "
                   "eingeschlossen)")
    s.add_argument("--bis", help="nur Sitzungen bis zu diesem Beginntag (JJJJ-MM-TT, UTC, "
                   "eingeschlossen)")
    s.add_argument("--status-url", help="https-Adresse, unter der die Person die Statusliste "
                   "veröffentlicht (ohne: kein Widerruf möglich)")
    s.add_argument("--zeitpunkt", help="Ausstellungszeit JJJJ-MM-TTThh:mm:ssZ (sonst jetzt)")
    s.set_defaults(f=cmd_ausstellen)

    s = sub.add_parser("aufsicht", help="Aufsichtsnachweis nach regeln/aufsicht-v0.1 ableiten")
    s.add_argument("-o", "--ausgabe", default="aufsicht.jwt")
    s.add_argument("--records", help="Ordner mit Sitzungsnachweisen (sonst <heim>/records)")
    s.add_argument("--domain", help="nur Sitzungen dieses ESCO-Fachgebiets")
    s.add_argument("--status-url", help="https-Adresse der Statusliste (ohne: nicht widerrufbar)")
    s.add_argument("--zeitpunkt", help="Ausstellungszeit JJJJ-MM-TTThh:mm:ssZ (sonst jetzt)")
    s.set_defaults(f=cmd_aufsicht)

    s = sub.add_parser("trailer", help="Assisted-by (und Zusammenfassung) für die Commit-Nachricht")
    s.add_argument("record", nargs="?", help="Sitzungsnachweis (JSON)")
    s.add_argument("--aktuell", action="store_true",
                   help="statt einer Datei: die jüngste Sitzung dieses Ordners aus <heim>/records")
    s.add_argument("--ordner", help="Arbeitsordner der Sitzung (sonst der aktuelle)")
    s.add_argument("--max-alter", type=float, default=12,
                   help="höchstens so viele Stunden vor jetzt beendet (Vorgabe 12)")
    s.add_argument("--zeitpunkt", help="Zeit statt jetzt (JJJJ-MM-TTThh:mm:ssZ)")
    s.add_argument("--zusammenfassung", action="store_true",
                   help="englischen Absatz fürs Changelog davor ausgeben")
    s.add_argument("--ohne-record", action="store_true", help="ohne Steerbook-Record-Trailer")
    s.set_defaults(f=cmd_trailer)

    s = sub.add_parser("commit-trailer", help="Haken prepare-commit-msg: Assisted-by an die "
                       "Nachricht hängen (hält nie einen Commit auf)")
    s.add_argument("nachricht", help="Datei mit der Commit-Nachricht")
    s.add_argument("quelle", nargs="?", help="Quelle laut git (merge, squash, …)")
    s.add_argument("sha", nargs="?", help=argparse.SUPPRESS)
    s.add_argument("--ordner", help="Arbeitsordner (sonst der aktuelle)")
    s.add_argument("--max-alter", type=float, default=12)
    s.add_argument("--zeitpunkt", help=argparse.SUPPRESS)
    s.add_argument("--ohne-record", action="store_true", help="ohne Steerbook-Record-Zeile")
    s.set_defaults(f=cmd_commit_trailer)

    s = sub.add_parser("git-hook-install", help="Git-Haken einrichten, der jedem Commit "
                       "Assisted-by anhängt (ohne --apply: nur zeigen)")
    s.add_argument("--repo", default=".", help="Arbeitsordner (sonst der aktuelle)")
    s.add_argument("--apply", action="store_true", help="wirklich schreiben")
    s.set_defaults(f=cmd_git_hook_install)

    s = sub.add_parser("git-hook-remove", help="eigenen Git-Haken entfernen "
                       "(ohne --apply: nur zeigen)")
    s.add_argument("--repo", default=".", help="Arbeitsordner (sonst der aktuelle)")
    s.add_argument("--apply", action="store_true", help="wirklich schreiben")
    s.set_defaults(f=cmd_git_hook_remove)

    s = sub.add_parser("struktur", help="Formatdrift: unbekannte Werte in zählrelevanten Feldern "
                       "(nur Zählungen, kein Inhalt; Code 1 bei Drift)")
    s.add_argument("ziele", nargs="+", help="Protokolle (*.jsonl) oder Ordner")
    s.add_argument("--alle-werte", action="store_true", help="auch alle bekannten Werte zählen")
    s.set_defaults(f=cmd_struktur)

    s = sub.add_parser("widerrufen", help="Statuseintrag als widerrufen markieren")
    s.add_argument("index", type=int)
    s.set_defaults(f=cmd_widerrufen)

    s = sub.add_parser("pruefen", help="Nachweis prüfen (Signatur, Zeitraum, Zahlen, Widerruf)")
    s.add_argument("nachweis", help="Datei mit dem VC-JWT")
    s.add_argument("--statusliste", help="Datei mit der Statusliste (VC-JWT)")
    s.add_argument("--records", help="Ordner mit den Sitzungsnachweisen (Belege)")
    s.add_argument("--protokolle", help="Ordner mit den Protokollen (*.jsonl, auch in "
                   "Unterordnern) zum Nachzählen")
    s.add_argument("--zeitpunkt", help="Prüfzeit JJJJ-MM-TTThh:mm:ssZ (sonst jetzt)")
    s.set_defaults(f=cmd_pruefen)

    s = sub.add_parser("pruefseite", help="Prüfseite (HTML, ohne Netz) schreiben")
    s.add_argument("-o", "--ausgabe", default="steerbook-pruefen.html")
    s.set_defaults(f=cmd_pruefseite)

    s = sub.add_parser("statusliste", help="Statusliste (Bitstring Status List) neu ausstellen")
    s.add_argument("-o", "--ausgabe", default="statusliste.jwt")
    s.add_argument("--zeitpunkt", help="Ausstellungszeit JJJJ-MM-TTThh:mm:ssZ (sonst jetzt)")
    s.set_defaults(f=cmd_statusliste)
    return p


def _meldung(e: Exception) -> str:
    if isinstance(e, OSError) and e.filename:
        return f"{e.filename}: {e.strerror}"
    return str(e)


def main(argv: list[str] | None = None) -> int:
    p = parser()
    a = p.parse_args(argv)
    if not hasattr(a, "f"):
        p.print_help()
        return 0
    try:
        return a.f(a)
    except (OSError, ValueError) as e:
        # Lesbare Meldung statt Traceback; mit STEERBOOK_DEBUG=1 kommt der Traceback.
        if os.environ.get("STEERBOOK_DEBUG"):
            raise
        print(f"FEHLER: {_meldung(e)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
