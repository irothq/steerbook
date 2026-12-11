# Prüfungen

Befehl (nie parallel, eine Reihenfolge):

```bash
.venv/bin/python -m pytest -q
.venv/bin/ruff check .
```

| Datei | Block | Was sie prüft |
|---|---|---|
| `tests/test_record_schema.py` | 1 | Schema des Sitzungsnachweises: 10 gültige, 10 ungültige, jeder am eigenen Feld; ID = Inhaltshash |
| `tests/test_korpus.py` | 2, 9 | Korpus `steerbook-cc` im Prüfstand-Schema v1, Hashes der Dateien, Bauskript reproduziert den Korpus byteweise, Extraktor gegen jeden Fall, Determinismus, Salz ändert nur Verweise, kein Inhalt im Nachweis, Kopie des Schemas = Nachbar |
| `tests/test_robust.py` | 9 | 40 Protokolle mit zufällig verdrehten Werten (feste Samen): nur gültiger Nachweis oder ExtraktionsFehler; fremde Dateien; BOM und CRLF |
| `tests/test_struktur.py` | 10 | Formatdrift: Korpus nur mit der absichtlichen Drift (Fall 0011); jeder vom Extraktor behandelte Wert ist bekannt und jede Herkunft hat eine Zuordnung; neuer Wert gemeldet, Inhalt nie; Befehlszeile Code 0/1 |
| `tests/test_cli_extract.py` | 2 | `steerbook extract` und `steerbook pruefstand-adapter` als Prozess |
| `tests/test_ausstellen.py` | 4 | Signatur der Sitzungsnachweise (manipuliert, fremd, fehlend); Nachweis gegen das **offizielle OB-3.0-JSON-Schema** (und das Schema greift: 4 kaputte Varianten rot); JWT-Kopf und Claims nach OB 3.0 § 8.2; Summen von Hand; Belege; Determinismus; keine Übertreibung im Text; Manipulation, `alg: none`; fremde Records abgewiesen; Entdoppeln; ESCO-Filter; Rundung; Bitstring Status List nach W3C (Bitreihenfolge, 16 KB, GZIP, `u`), Widerruf |
| `tests/test_cli_kette.py` | 4 | Hook → abarbeiten (signiert) → ausstellen → widerrufen → Statusliste, alles als Prozess |
| `tests/test_pruefen.py` | 5 | Prüfer: 14 Urteile von Hand (gültig, manipuliert, abgelaufen, zu früh, fremder Schlüssel, Claims, unbekanntes Regelwerk, Belegzahl, keine OB, 5× Widerruf); Belege; Nachzählen aus Protokollen (aufgeblasene, neu signierte Zahlen fallen auf); Befehlszeile |
| `tests/test_pruefer_html.py` | 5 | Prüfseite: Prüfkern läuft in Node (WebCrypto) und liefert für alle Paritätsfälle dieselben Befunde wie Python; ohne Netz; Regelwerke eingesetzt; klare Meldung ohne WebCrypto; Anzeige in en/de/es/fr (jede Meldung übersetzt, gleiche Schlüssel und Platzhalter); Base64url in Python und JS gleich |
| `tests/test_aufsicht.py` | 6 | Aufsichtsnachweis: genau Stufe 1; jede Schwelle um eins verfehlt (Sitzungen, Tage, aktive Zeit, Aufträge, Eingriffe, Quote) meldet genau diese; Quote genau 2,0 %; nur Abnicken → nichts; 365-Tage-Fenster; Stufe 3 braucht zwei Modelle; OB-3.0-Schema; Prüfer erkennt Regelwerk und rechnet die Stufe aus den Belegen nach (hochgesetzte Stufe fällt auf); Befehlszeile |
| `tests/test_trailer.py` | 7 | `Assisted-by` nach LLVM; Changelog-Absatz von Hand (Einzahl/Mehrzahl, ohne Tests); `git interpret-trailers --parse` liest die Trailer in drei Nachrichtenformen; nie `Signed-off-by`; Befehlszeile |
| `tests/test_pruefer_robust.py` | 11 | 60 verdrehte, neu signierte Nutzlasten: Python und Prüfseite (Node) stürzen nie ab und liefern dieselben Befunde; Größengrenze (8 000 000 Zeichen); 30. Februar und `type` als Text werden in beiden gleich abgewiesen; Signatur mit Fremdzeichen oder verschobenen Restbits wird in beiden abgewiesen |
| `tests/test_beispiele.py` | 12 | Beispiele in `beispiele/`: Nachweise gültig, Belege signiert und nachgerechnet, OB-3.0-Schema, kein privates Material, Erzeugungsskript läuft |
| `tests/test_revision.py` | Revision | Beim Durchlesen gefundene Fehler, jeder mit eigener Prüfung (u. a. Nachzählen in Unterordnern, riesige Zeile, Steuerzeichen, `status`): Zeitstempel am Bereichsrand, Warteschlange (Gift-Eintrag, beschädigter alter Nachweis, Fehlerspur, relative Pfade, Liegengebliebenes), Statusliste (Index, Adresse, kein verbrauchter Index), Befehlszeile ohne Traceback, Wallet (Ort und Grund, gleichzeitiges Anlegen, Dateirechte), loses Ersatzzeichen, unmögliche Daten, strenges base64url |
| `tests/test_commit_trailer.py` | 17 | `Assisted-by` bei jedem Commit: Zuordnung über den Ordner (jüngste, anderes Projekt, zu alt, Symlink, ohne Wallet), Trailer vor den Kommentarzeilen und nie doppelt, merge/squash in Ruhe, echtes git: Haken einrichten, Commit und `--amend`, anderer Ordner, kaputte Wallet hält den Commit nicht auf, fremder Haken bleibt, entfernen, `core.hooksPath` |
| `tests/test_zeitraum.py` | 16 | `ausstellen --von/--bis`: beide Grenzen gelten mit (Sitzungen am ersten und am letzten Tag, eine Sitzung mit Beginn am letzten Tag und Ende danach), nur von / nur bis, kein Zeitraum = alle, leerer Zeitraum nennt ihn, ungültige oder verdrehte Daten, Belege = nur die enthaltenen Records, der Nachweis besteht die Prüfung auch mit allen Records, Befehlszeile |
| `tests/test_hook_einrichten.py` | 15 | `hook-install` / `hook-remove`: zeigt ohne `--apply` nur; legt an; behält alles andere und sichert; zweites Mal ändert nichts; kaputte oder fremd geformte Einstellungen bleiben unberührt; entfernt nur den eigenen Eintrag und räumt leere Behälter auf; der eingetragene Befehl läuft wie in Claude Code; `status` zeigt den Hook |
| `tests/test_web.py` | Web | `web/`: baut ohne Marken-Dateien und besteht `web/check.py`; keine persönlichen Pfade; Zahlen aus dem Repository |
| `tests/test_hook.py` | 3 | Hook < 1 s bei 50 MB, ohne schwere Importe; Fehler still; Warteschlange entdoppelt, Fehlergründe ohne Inhalt; Fortsetzung ersetzt, kürzer nicht; Sperre; Hintergrundlauf erzeugt den Nachweis; Wallet einmalig, 0600, did:jwk ohne `d` |

Regeln: Erwartungswerte stammen nie aus dem Prüfling (Korpus: von Hand je Szenario in
`korpus/steerbook-cc/bauen.py`). Jede Prüfung wurde einmal absichtlich zum Scheitern gebracht:

- Block 1: `minimum` aus `zahl` entfernt → `negative_zahl` rot.
- Block 2: Pause `<` statt `<=` → Fall 0013 rot; Ergebnisse nicht entdoppelt → Fall 0017 rot.
- Block 3: Hook lädt `wallet` (und damit cryptography) → `test_hook_schnell_und_ohne_schwere_importe` rot.
- Block 4: Rundung abgeschnitten statt kaufmännisch → 3 Fälle von `test_zehntel` rot; das
  OB-3.0-Schema prüft dauerhaft vier kaputte Varianten (`test_ob3_schema_greift`).
- Block 5: Ablaufprüfung im JS ausgeschaltet → `test_node_gleiche_urteile_wie_python` rot (Fall
  `abgelaufen`). Gefunden beim Bau: JS las die Nutzlast vor der Signatur (anderer Befund als
  Python) — behoben; ohne sicheren Kontext fehlte `crypto.subtle` (technische Meldung) — jetzt
  klare Meldung mit Prüfung.

- Block 6: Tage-Schwelle ignoriert → `tage 4/5` und `test_ohne_stufe_kein_nachweis` rot.
- Block 7: Leerzeile vor den Trailern weggelassen → 2 Fälle von `test_git_liest_die_trailer` rot.
- Block 9: `test_robust.py` zuerst geschrieben: 40 von 40 Samen stürzten ab (`.get` auf fremde
  Typen, nicht hashbare Werte, tiefe Schachtelung) — behoben. `cancelled` aus den Regeln
  genommen → Fall 0023 rot. Korpus jetzt 25 Fälle; die 17 alten sind byteweise unverändert.
- Block 10: Zuordnung `coordinator → system` entfernt → Fall 0026 und
  `test_struktur_kennt_was_der_extraktor_behandelt` rot.
- Block 11: `test_pruefer_robust.py` zuerst: Python stürzte bei Nutzlast `null` ab. Behoben
  (typsichere Zugriffe in beiden Prüfern, gleiche Reihenfolge). JS ohne `Array.isArray` bei
  `type` → 2 Prüfungen rot (Teilstring-Treffer in einem Text).
- Block 12: Wert im Beispiel `steerbook.json` geändert und ein Feld aus `docs/SPEC.md` entfernt
  → `test_steerbook_beispiel` und `test_spezifikation_beschreibt_jedes_feld` rot.
- 13.11. (Umbenennung Werkbuch → Steerbook, Lizenzen): `$id` der Prüfstand-Kopie geändert →
  `test_kopie_gleich_dem_nachbarn` rot (vergleicht jetzt ohne `title`, Nachbar heißt Conformbench).
  Ein Byte an die OB-3.0-Schemadatei gehängt → 2 Prüfungen in `test_beispiele.py` rot (sha256).
  Ohne die Datei: 243 grün, 10 übersprungen.
- 13.11. (Export): `test_hook_schnell_und_ohne_schwere_importe` war zufällig rot (1,51 s) — die
  Uhr maß den Start des Interpreters mit, und unter Last brauchte schon `import json` 0,46 s. Jetzt:
  Zeit im Prozess ab dem Import, schnellster von drei Läufen < 0,5 s; dazu ohne Uhr
  `test_hook_liest_das_protokoll_nicht` (Protokoll als FIFO: jedes Lesen bliebe hängen). Hook liest
  das ganze Protokoll → beide rot.
- 13.11. (Revision, `tests/test_revision.py`, zuerst geschrieben: 32 von 33 rot, die eine grüne
  prüfte eine Regel, die schon galt): Zeitstempel `9999-…-05:00` / `0001-…+05:00` ließen den
  Extraktor abstürzen (Jahr 10000/0 in UTC); ein unlesbares Protokoll oder ein beschädigter alter
  Nachweis blockierte die ganze Warteschlange, und der Hintergrundlauf (Ausgabe verworfen) hinterließ
  keine Spur; relative `transcript_path` wurden unverändert eingereiht; liegengebliebene Arbeit hielt
  neue Einträge bis zum nächsten Lauf zurück; `widerrufen(-1)` vergiftete die Statusliste für immer;
  ein fehlgeschlagenes `ausstellen --status-url` verbrauchte einen Index; Statusadressen ohne
  Rechnername oder mit `#` wurden angenommen; die Befehlszeile zeigte Tracebacks (Datei fehlt,
  Ordner statt Datei, falsches Salz oder `--zeitpunkt`, kaputtes JSON, Nicht-ASCII im Nachweis);
  `extract` legte still eine Wallet mit privatem Schlüssel an und gab Nachweise mit ungültigem
  `--domain` aus; `struktur` auf einem Ordner ohne Protokolle meldete «keine Drift» mit Code 0;
  kaputte Wallet-Dateien meldeten rohe Fehler, gleichzeitiges Anlegen warf `FileExistsError`,
  offene Dateirechte blieben unbemerkt.
- 13.11. (Revision, zweiter Teil, wieder zuerst rot): ein loses Ersatzzeichen (`\\ud800`) in
  Sitzungs-ID oder Ordner ließ das Salzen abstürzen; Daten wie der 30. Februar erfüllten das Muster
  und ließen `pruefe_record` abstürzen; Python nahm vier Fremdzeichen in einer Signatur und
  verschobene Restbits an, die Prüfseite (`atob`) lehnte Fremdzeichen ab — zwei Prüfer, zwei
  Urteile; jetzt streng und gleich (neue Paritätsfälle `signatur_mit_muell`,
  `signatur_nicht_kanonisch`). Neuer Korpusfall 0027 hält Zeit am Bereichsrand und das lose
  Ersatzzeichen fest. Neu mit Prüfung: `steerbook status`, `--version`, Hilfe ohne Argumente,
  `abarbeiten` meldet Fehler mit Code 1 und dem Ort von `fehler.jsonl`.
- 13.11. (Revision, dritter Teil, zuerst rot): `pruefen --protokolle` fand nur Dateien direkt im
  Ordner (Claude Code legt sie in Projektunterordnern ab) und brach bei einer unlesbaren Datei ab;
  ein falsch geschriebener Ordner wurde als «ohne Protokoll» gemeldet; eine einzige riesige Zeile
  wurde ganz in den Speicher geladen (jetzt Grenze 64 MiB, der Rest wird nur gehasht);
  Steuerzeichen (Zeilenumbruch am Ende, das `$` des Python-Regex lässt ihn durch) kamen durch das
  Schema und zerrissen den `Assisted-by:`-Trailer. Messung: 200 MB Protokoll in 23 s bei hoher
  Last des Rechners (8,6 MB/s), Spitze 40 MB Speicher, linear.
- 13./14.11. (Mutationsprobe auf einer Kopie des Commits `6753584`, 23 Mutanten): 19 getötet. 4
  überlebten: zwei gleichwertige (`len % 4 == 1` in Python und JS — der Dekodierer lehnt das ohnehin
  ab), zwei echte Lücken, danach mit Prüfungen geschlossen: kein Test lehnte einen Schlüssel unter
  2048 Bit ab (jetzt Paritätsfall `schluessel_zu_kurz`, 1024-Bit-Wallet) und der Zweig `Länge mod 4
  = 3` der strengen Dekodierung in der Prüfseite wurde nie ausgeübt (jetzt
  `test_base64url_gleich_in_python_und_js`, von Hand erwartete Bytes, beide Prüfer).
- 14.11. (Prüfseite in vier Sprachen, zuerst rot): `test_vier_sprachen_mit_gleichen_schluesseln`,
  `test_seite_benutzt_nur_vorhandene_schluessel`, `test_jede_meldung_in_jeder_sprache_…`,
  `test_jeder_befund_des_kerns_wird_uebersetzt` (alle Meldungen aus den 15 Paritäts- und 60
  Verdrehfällen: in en/es/fr nichts Deutsches), Kern und Python bleiben gleich. Angesehen im
  Browser (es, fr; 375 px, kein waagrechtes Scrollen), mit echtem WebCrypto über `127.0.0.1`.
- 14.11. (Webseite `web/`): `tests/test_web.py` — baut ohne Marken-Dateien, besteht `check.py`, keine
  persönlichen Pfade, Zahlen der Seiten = Zahlen des Repositorys (`n_cases` um eins erhöht → rot).

Ansicht: Prüfseite gerendert angesehen (Desktop und 375 px, kein waagrechtes Scrollen). Im
Vorschaufenster gibt es kein WebCrypto (`data:`-Ansicht); der gültige Zustand wurde dort mit
einem Platzhalter für `crypto.subtle` nur auf Darstellung geprüft. Die echte Kryptographie prüft
Node 22 (`test_pruefer_html.py`).

Korpus neu bauen: `.venv/bin/python korpus/steerbook-cc/bauen.py` (der Test vergleicht byteweise).

- 11.12. (Block 15, Hook ein- und austragen): 15 Prüfungen zuerst rot (Unterbefehl fehlte). Eine eigene
  Prüfung war zunächst wertlos (`… or sys.platform` immer wahr) und wurde durch einen echten
  Zustand ersetzt: nach dem Einreihen steht der Eintrag in der Warteschlange, in Arbeit oder als
  Fehler vermerkt. Die Webseite brach beim Bauen ab, weil die zwei neuen Befehle in den vier
  Sprachen keine Beschreibung hatten — der Wächter der Seite hat gewirkt.
- 11.12. (Block 16, Zeitraum): 10 von 11 Prüfungen zuerst rot (die elfte, «kein Zeitraum = alle», galt
  schon). Grenzfall von Hand festgelegt: maßgeblich ist der Tag des **Beginns** (UTC); eine Sitzung,
  die am letzten Tag beginnt und danach endet, gehört dazu.
- 11.12. (Block 17, Trailer bei jedem Commit): 18 von 19 Prüfungen auf Anhieb grün; eine rot durch
  einen Fehler der Prüfung selbst (`git commit --amend` eines leeren Commits braucht
  `--allow-empty`). Die Zuordnung lief gegen echtes git in Prüfordnern (Commit, Amend, `core.hooksPath`).
- 11.12. (Mutationsprobe Blöcke 15–17 auf einer Kopie des Commits `45dabd3`, 17 Mutanten): 14
  getötet, 3 überlebten, alle echte Lücken der Prüfungen, danach geschlossen: der Grund von «von
  nach bis» wurde nicht geprüft (jede Zeitraum-Meldung genügte), das strenge Datumsformat
  (`2026-3-1`) fehlte, und `trailer` ohne oder mit beiden Angaben (Datei und `--aktuell`) war
  ungeprüft.
