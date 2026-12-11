# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: CC-BY-4.0
# Deutsche Texte. Zahlen sind Platzhalter [[...]], die build.py aus dem Repository füllt.
L = {
    "code": "de", "hreflang": "de", "locale": "de_DE", "name": "Deutsch", "short": "de",
    "slugs": {"how": "so-funktioniert-es", "verify": "nachweis-pruefen",
              "oversight": "menschliche-aufsicht-ki-verordnung",
              "trailer": "ki-einsatz-im-commit-kennzeichnen", "faq": "haeufige-fragen"},
    "nav": {"home": "Start", "how": "So funktioniert es", "verify": "Nachweis prüfen",
            "oversight": "Menschliche Aufsicht", "trailer": "Assisted-by im Commit", "faq": "Häufige Fragen"},
    "root_desc": "Open-Source-Nachweis menschlicher Aufsicht in Sitzungen mit KI-Agenten. Sprache wählen.",
    "feature_list": [
        "Signierte Sitzungsnachweise mit nur Zählungen, Zeiten und Hashes",
        "Open-Badges-3.0-Nachweise über viele Sitzungen",
        "Aufsichtsnachweis nach öffentlichen Regeln",
        "Prüfseite ohne Netz und Prüfer für die Befehlszeile",
        "Assisted-by-Trailer für Commits",
        "Konformitätskorpus und englische Spezifikation",
    ],
    "ui": {
        "skip": "Zum Inhalt springen", "nav_label": "Hauptmenü", "lang_label": "Sprache",
        "footer_label": "Fußzeile",
        "code": "Quellcode auf GitHub", "imprint": "Impressum", "privacy": "Datenschutz",
        "licence": "Code: Apache-2.0. Spezifikation, Schema, Regeln und Korpus: CC BY 4.0.",
        "product": "Ein Produkt von irot",
        "not_cert": "Steerbook ist keine Zertifizierung und kein Nachweis nach der KI-Verordnung.",
        "facts": {"metrics": "Kennzahlen", "cases": "Konformitätsfälle", "tests": "Testfunktionen",
                  "commands": "Befehle", "levels": "Ebenen"},
        "rec": {"caption": "Drei Beispiel-Sitzungsnachweise aus dem Repository (erfundene Sitzungen, Wegwerf-Schlüssel)",
                "record": "Nachweis", "prompts": "Aufträge", "interruptions": "Unterbrochen",
                "rejections": "Abgelehnt", "corrections": "Korrekturen", "tool_calls": "Werkzeugaufrufe",
                "tests": "Tests ok / gelaufen"},
        "cred": {"caption": "Steerbook-Nachweis über diese drei Sitzungsnachweise (echte Beispieldatei)",
                 "metric": "Kennzahl", "value": "Wert"},
        "supcred": {"caption": "Aufsichtsnachweis über {n} erfundene Sitzungen, die genau Stufe 1 erreichen (echte Beispieldatei)",
                    "metric": "Messgröße", "value": "Wert"},
        "levels": {"caption": "Mindestwerte je Stufe (Regelwerk aufsicht-v0.1, Entwurfsschwellen)",
                   "measure": "Messgröße", "level": "Stufe"},
        "cmds": {"caption": "Das Werkzeug für die Befehlszeile", "cmd": "Befehl", "what": "Wofür"},
    },
    "metrics": {
        "sitzungen": "Sitzungen", "aktive_stunden": "Aktive Stunden", "auftraege": "Aufträge der Person",
        "eingriffe": "Eingriffe mitten im Zug", "unterbrechungen": "Unterbrechungen",
        "ablehnungen": "Abgelehnte Werkzeugaufrufe", "korrekturen": "Korrekturen",
        "uebernahmen": "Übernahmen (Vorschlag vor Annahme geändert)",
        "werkzeugaufrufe": "Werkzeugaufrufe des Agenten", "testlaeufe": "Testläufe", "commits": "Commits",
        "korrekturquote": "Korrekturquote", "ablehnungsquote": "Ablehnungsquote",
        "eingriffe_je_stunde": "Eingriffe je aktive Stunde", "werkzeuge": "Verschiedene Agentenwerkzeuge",
        "modelle": "Verschiedene Modelle",
    },
    "sup_metrics": {
        "stufe": "Erreichte Stufe", "sitzungen": "Sitzungen", "tage": "Verschiedene Tage mit einer Sitzung",
        "aktive_stunden": "Aktive Stunden", "auftraege": "Aufträge der Person",
        "eingriffe": "Eingriffe, Ablehnungen und Übernahmen", "eingriffsquote": "Eingriffsquote",
        "modelle": "Verschiedene Modelle",
    },
    "commands": {
        "extract": "Sitzungsnachweis aus einem Claude-Code-Protokoll",
        "pruefstand-adapter": "System unter Prüfung für den Conformbench-Runner (Konformitätskorpus)",
        "hook-sessionend": "Hook für das Ereignis SessionEnd von Claude Code (wird nicht automatisch eingerichtet)",
        "abarbeiten": "Warteschlange in signierte Sitzungsnachweise umwandeln",
        "hook-install": "Hook in die Einstellungen von Claude Code eintragen (zeigt zuerst; schreibt nur mit --apply)",
        "hook-remove": "Nur diesen Hook aus den Einstellungen von Claude Code entfernen (zeigt zuerst; schreibt nur mit --apply)",
        "status": "Übersicht (nur lesen): Wallet, Sitzungsnachweise, Warteschlange, Fehler; kommen Sitzungen an?",
        "wallet": "Wallet anlegen oder anzeigen (did:jwk)",
        "ausstellen": "Steerbook-Nachweis ausstellen",
        "aufsicht": "Aufsichtsnachweis nach den öffentlichen Regeln ableiten, oder sagen, was fehlt",
        "trailer": "Assisted-by-Trailer und Changelog-Absatz für einen Commit",
        "commit-trailer": "Der Git-Haken selbst: hängt Assisted-by der letzten Sitzung dieses Ordners an die Commit-Nachricht (hält nie einen Commit auf)",
        "git-hook-install": "Git-Haken einrichten, der jedem Commit den Assisted-by-Trailer anhängt (zeigt zuerst; schreibt nur mit --apply)",
        "git-hook-remove": "Nur diesen Git-Haken entfernen (zeigt zuerst; schreibt nur mit --apply)",
        "struktur": "Formatdrift im Protokoll prüfen (nur Zählungen; Code 1 bei Drift)",
        "widerrufen": "Statuseintrag als widerrufen markieren",
        "statusliste": "Widerrufsliste schreiben (W3C Bitstring Status List)",
        "pruefen": "Nachweis prüfen; auf Wunsch aus Sitzungsnachweisen und Protokollen nachzählen",
        "pruefseite": "Prüfseite schreiben (eine HTML-Datei, ohne Netz)",
    },
    "pages": {},
    "faq": [],
}

P = L["pages"]

P["home"] = {
    "title": "Steerbook: menschliche Aufsicht über KI-Agenten nachweisen",
    "desc": "Das Open-Source-Werkzeug Steerbook zählt aus den Protokollen von KI-Agenten, was Sie entschieden, gestoppt und abgelehnt haben. Signiert und offline prüfbar.",
    "kicker": "Open Source · irot Steerbook",
    "h1": "Menschliche Aufsicht über KI-Agenten nachweisen",
    "lead": "irot Steerbook zählt, was Sie in einer Sitzung mit einem KI-Agenten entschieden, unterbrochen, abgelehnt und korrigiert haben. Es liest das eigene Protokoll des Agenten, behält nur Zählungen, Zeiten und Hashes und macht daraus signierte Sitzungsnachweise und Open-Badges-Nachweise, die jeder prüfen kann.",
    "body": """
<div class="cta"><a class="btn" href="[[link:how]]">So funktioniert es</a><a class="btn alt" href="[[ghroot]]">Quellcode auf GitHub</a></div>
[[c:facts]]

<h2 id="problem">Das Problem</h2>
<p>Immer mehr Open-Source-Projekte, Arbeitgeber und Auftraggeber wollen wissen, wie Menschen KI-Werkzeuge eingesetzt haben. „Ich habe alles geprüft“ ist schnell geschrieben und schwer zu kontrollieren. Dabei hält das Sitzungsprotokoll des Agenten Zeile für Zeile fest, was Sie getippt, wann Sie den Agenten gestoppt und welche Werkzeugaufrufe Sie abgelehnt haben. Steerbook zählt genau das und sonst nichts.</p>
<p>„Human in the loop“, der Mensch im Entscheidungsprozess, bleibt damit nicht bei einer Behauptung. Heute liest Steerbook die Sitzungsprotokolle von Claude Code. Das Format ist offen, damit andere Werkzeuge eigene Leser ergänzen können.</p>

<h2 id="levels">Drei Ebenen, jede prüfbar</h2>
<div class="cards">
<div class="card"><span class="n">1</span><h3>Sitzungsnachweis</h3><p>Eine kleine JSON-Datei je Sitzung (<code>[[schema_id]]</code>) mit nur Zählungen, Zeiten und Hashes: kein Text, keine Pfade, keine Dateinamen. Auf Ihrem Rechner erzeugt, mit Ihrem Schlüssel signiert, aus dem Protokoll reproduzierbar.</p></div>
<div class="card"><span class="n">2</span><h3>Steerbook-Nachweis</h3><p>Ein Open-Badges-3.0-Nachweis (VC-JWT, RS256) über viele Sitzungsnachweise, mit [[n_metrics]] Kennzahlen wie Aufträgen, Unterbrechungen, abgelehnten Werkzeugaufrufen und Korrekturen.</p></div>
<div class="card"><span class="n">3</span><h3>Aufsichtsnachweis</h3><p>Dasselbe Format, abgeleitet nach <a href="[[link:oversight]]#levels">öffentlichen Regeln</a>. Keine Prüfung, kein Kurs, kein Personenregister, kein Abnahmeprotokoll.</p></div>
</div>

<h2 id="for-whom">Für wen</h2>
<ul>
<li><strong>Entwicklerinnen und Entwickler, die KI-Einsatz offenlegen müssen.</strong> Manche Projekte verlangen einen <code>Assisted-by</code>-Trailer in der Commit-Nachricht. Steerbook gibt ihn aus, mit Zahlen, die sich belegen lassen. <a href="[[link:trailer]]">KI-Einsatz im Commit kennzeichnen</a></li>
<li><strong>Teams, die Agenten beaufsichtigen.</strong> Eine gemeinsame Definition, was ein Auftrag, eine Unterbrechung oder eine Ablehnung ist, geprüft an einem öffentlichen Korpus mit [[n_cases]] Fällen. Nichts verlässt den Rechner, solange Sie es nicht senden.</li>
<li><strong>Menschen, die ihre Aufsichtsarbeit mitnehmen wollen.</strong> Der Nachweis liegt in Ihrer eigenen Wallet. Kein Konto, kein Register, kein Server dazwischen.</li>
</ul>

<h2 id="example">Ein echtes Beispiel</h2>
<p>Diese Zahlen liest das Bauskript dieser Webseite aus den Beispieldateien des Repositorys: drei erfundene Sitzungen aus dem Konformitätskorpus, signiert mit einem Wegwerf-Schlüssel.</p>
[[c:rec_table]]
<p>Über diese Sitzungsnachweise meldet der Steerbook-Nachweis: Sitzungen [[ex_sessions]], Aufträge der Person [[ex_prompts]], Unterbrechungen [[ex_interruptions]], abgelehnte Werkzeugaufrufe [[ex_rejections]], Werkzeugaufrufe des Agenten [[ex_tool_calls]]. Für eine Sitzung gibt <code>steerbook trailer</code> Folgendes für die Commit-Nachricht aus (die Ausgabe ist englisch):</p>
[[c:trailer]]

<div class="note" id="not">
<h2>Was es nicht ist</h2>
<ul>
<li>Keine Zertifizierung, kein Siegel.</li>
<li>Kein Nachweis nach Art. 14 oder Art. 26 der KI-Verordnung. <a href="[[link:oversight]]">Warum nicht</a></li>
<li>Kein Personenregister und kein Abnahmeprotokoll.</li>
<li>Die Nachweise sind selbst ausgestellt. Prüfbar ist, dass sie unverändert und aus den Protokollen reproduzierbar sind.</li>
</ul>
</div>

<h2 id="open">Offen, und ehrlich über die Grenzen</h2>
<p>Der Code steht unter Apache-2.0, Spezifikation, Schema, Regeln und Korpus unter CC BY 4.0. Die <a href="[[gh:docs/SPEC.md]]">Spezifikation</a> ([[spec_version]], Entwurf vom [[spec_date]]) ist englisch. Das Repository enthält [[n_tests]] Testfunktionen in [[n_test_files]] Dateien und einen Konformitätskorpus mit [[n_cases]] erfundenen Fällen.</p>
<p>Es gibt nur den Leser für Claude Code. Ein Leser für Cursor ist nicht gebaut: Das Sitzungsformat ist nicht öffentlich beschrieben, und es gibt kein Signal für eine Ablehnung. <a href="[[gh:docs/CURSOR.md]]">Die Gründe sind aufgeschrieben</a>. Befehlsnamen und die meisten Meldungen des Werkzeugs sind noch deutsch.</p>
<p><a href="[[link:verify]]">Nachweis prüfen</a> · <a href="[[link:faq]]">Häufige Fragen</a></p>
""",
}

P["how"] = {
    "title": "So funktioniert Steerbook: vom Protokoll zum Nachweis",
    "desc": "Schritt für Schritt: Steerbook liest das Protokoll Ihres Agenten, schreibt einen signierten Nachweis aus Zählungen und Hashes und stellt einen Open-Badge aus.",
    "kicker": "So funktioniert es",
    "h1": "So macht Steerbook aus einem Sitzungsprotokoll einen Nachweis",
    "lead": "Sechs Schritte, alle auf Ihrem Rechner. Nur das verlässt ihn, was Sie weitergeben: ein signierter Nachweis, ein Sitzungsnachweis oder ein Commit-Trailer.",
    "body": """
<h2 id="steps">Die Schritte</h2>
<ol class="steps">
<li><strong>Ihr Agent schreibt sein Protokoll.</strong> Claude Code legt jede Sitzung als JSONL-Datei ab. Daran ändert Steerbook nichts.</li>
<li><strong>Ein Hook reiht die Sitzung ein (optional).</strong> <code>steerbook hook-sessionend</code> läuft, wenn eine Claude-Code-Sitzung endet, schreibt eine Zeile in eine Warteschlange und startet die Verarbeitung im Hintergrund. Er wird nie automatisch eingerichtet: Das ist eine dauerhafte Einstellung und braucht Ihr Ja. <code>steerbook hook-install</code> zeigt, was in Ihren Einstellungen von Claude Code dazukäme, und schreibt nur mit <code>--apply</code>; <code>steerbook hook-remove</code> nimmt genau diesen Eintrag wieder heraus. Er liest das Protokoll nicht und bleibt daher schnell; die Tests messen unter einer Sekunde bei einem Protokoll von 50 MB. Ohne Hook rufen Sie <code>steerbook extract &lt;protokoll.jsonl&gt;</code> von Hand auf.</li>
<li><strong>Aus der Warteschlange werden signierte Sitzungsnachweise.</strong> <code>steerbook abarbeiten</code> (der Hook startet es; Sie können es auch selbst aufrufen) schreibt je Sitzung einen Nachweis nach <code>~/.steerbook/records/</code>. Eine fortgesetzte Sitzung mit längerem Protokoll ersetzt ihren älteren Nachweis. Was nicht geht, steht mit Grund, aber nie mit Inhalt, in <code>~/.steerbook/fehler.jsonl</code>; <code>steerbook status</code> zeigt, ob Sitzungen ankommen.</li>
<li><strong>Sie stellen den Nachweis aus.</strong> <code>steerbook ausstellen -o steerbook.jwt</code> fasst die Sitzungsnachweise zu einem Open-Badges-3.0-Nachweis mit [[n_metrics]] Kennzahlen zusammen. Er gilt [[valid_days]] Tage und führt die Sitzungsnachweise als Beleg auf.</li>
<li><strong>Wahlweise der Aufsichtsnachweis.</strong> <code>steerbook aufsicht -o aufsicht.jwt</code> wendet die <a href="[[link:oversight]]#levels">öffentlichen Regeln</a> an oder sagt Ihnen, was für Stufe 1 fehlt.</li>
<li><strong>Jeder kann prüfen.</strong> Mit <code>steerbook pruefen</code> oder mit einer einzigen HTML-Seite, die kein Netz braucht. <a href="[[link:verify]]">Nachweis prüfen</a></li>
</ol>

<h2 id="record">Was ein Sitzungsnachweis enthält</h2>
<ul>
<li>Name und Version des Werkzeugs, die in der Sitzung gesehenen Modelle.</li>
<li>Beginn, Ende und aktive Sekunden (die Summe der Abstände zwischen Protokolleinträgen von höchstens 600 Sekunden).</li>
<li>Zwei gesalzene Verweise (Sitzung und Projekt), die nur Sie nachrechnen können, weil das Salz Ihres ist.</li>
<li>SHA-256-Hash und Größe der rohen Protokolldatei, damit sich der Nachweis dem Protokoll zuordnen lässt, aus dem er stammt.</li>
<li>Zähler für die Person, den Agenten und das Ergebnis (Commits, Testläufe).</li>
<li>Version und Hash des Regelwerks, das gezählt hat, und die Liste der Felder, die auf einer Heuristik beruhen.</li>
</ul>
<p>Er enthält keine Aufträge im Wortlaut, keine Modellausgaben, keine Pfade und keine Dateinamen. Jedes Objekt im Schema ist geschlossen, es kann also nichts anderes hineingeraten.</p>

<h2 id="human">Was als Person zählt</h2>
<ul>
<li><strong>Aufträge</strong>: Nachrichten, die Sie getippt haben, auch solche, die in der Warteschlange standen, während der Agent arbeitete.</li>
<li><strong>Unterbrechungen</strong>: Sie haben den Agenten gestoppt. <strong>Eingriffe</strong>: Unterbrechungen plus Ihre Nachrichten, die mitten im Zug ankamen.</li>
<li><strong>Ablehnungen</strong>: Werkzeugaufrufe, die Sie auf Nachfrage abgelehnt haben. <strong>Freigaben</strong>: Werkzeugaufrufe, die Sie auf Nachfrage ausdrücklich erlaubt haben.</li>
<li><strong>Übernahmen</strong>: Sie haben den Änderungsvorschlag des Agenten vor der Annahme selbst geändert.</li>
<li><strong>Korrekturen</strong> und <strong>externe Änderungen</strong> sind Heuristiken und in jedem Nachweis als solche gekennzeichnet.</li>
</ul>
<p>Alles, was Unteragenten tun, zählt für den Agenten, nie für Sie. Nachrichten anderer Sitzungen, von Zeitplänen, koordinierenden Sitzungen oder dem System zählen nie als Person.</p>

<h2 id="metrics">Die [[n_metrics]] Kennzahlen</h2>
[[c:metric_list]]
<p>Jede Kennzahl hat eine öffentliche Formel. Quoten stehen mit einer Nachkommastelle, gerechnet mit ganzen Zahlen und kaufmännisch gerundet. Im Nachweis ist das Regelwerk durch seinen Hash benannt.</p>

<h2 id="commands">Das Werkzeug für die Befehlszeile</h2>
[[c:commands]]
<p>Installation aus einem Klon des Repositorys mit Python [[python]] oder neuer: <code>python3 -m venv .venv &amp;&amp; .venv/bin/pip install -e .</code> Die Befehlsnamen sind deutsch, die meisten Meldungen ebenfalls; die Spezifikation ist englisch.</p>

<h2 id="limits">Grenzen, die Sie kennen sollten</h2>
<ul>
<li>Heute lassen sich nur Protokolle von Claude Code lesen. Der Leser für Cursor ist nicht gebaut; das Format ist offen, andere können Leser ergänzen.</li>
<li>Claude Code ändert sein Protokollformat ohne Ankündigung. <code>steerbook struktur</code> meldet unbekannte Werte in den Feldern, von denen die Zählung abhängt (Code 1). So fällt eine Drift auf, statt unbemerkt falsch zu zählen.</li>
<li>Der Hook bekommt nur das Hauptprotokoll. Werkzeugaufrufe von Unteragenten fehlen in der Zahl der Agentenaufrufe; Ihre eigenen Nachrichten stehen ohnehin im Hauptprotokoll.</li>
</ul>
<p>Mehr: <a href="[[gh:docs/SPEC.md]]">Spezifikation</a>, <a href="[[gh:docs/HOOK.md]]">Hook einrichten</a>, <a href="[[gh:docs/STRUKTUR.md]]">Formatdrift</a>.</p>
""",
}

P["verify"] = {
    "title": "Steerbook-Nachweis offline prüfen, ohne Upload",
    "desc": "Prüfen Sie einen Steerbook-Nachweis mit einer HTML-Datei ohne Netz oder in der Befehlszeile und rechnen Sie die Zahlen aus den Protokollen nach.",
    "kicker": "Prüfung",
    "h1": "Steerbook-Nachweis offline prüfen",
    "lead": "Wer einen Nachweis bekommt, kann ihn prüfen, ohne der Person zu vertrauen, die ihn geschickt hat, und ohne ihn irgendwohin zu senden. Diese Webseite betreibt keinen Prüfer und lädt nichts hoch.",
    "body": """
<h2 id="ways">Zwei Wege zur Prüfung</h2>
<ul>
<li><strong>Die Prüfseite.</strong> <code>steerbook pruefseite -o verify.html</code> schreibt eine HTML-Datei mit den Prüfungen und den bekannten Regelwerken. Sie lädt nichts aus dem Netz. Öffnen Sie sie im Browser, fügen Sie den Nachweis ein oder laden Sie die Datei, und geben Sie auf Wunsch eine Widerrufsliste dazu. Die Signatur prüft WebCrypto des Browsers; das geht aus einer lokalen Datei oder über https. Die Texte der Seite sind deutsch.</li>
<li><strong>Die Befehlszeile.</strong> <code>steerbook pruefen steerbook.jwt</code> führt dieselben Prüfungen in derselben Reihenfolge aus. Mit <code>--records &lt;ordner&gt;</code> und <code>--protokolle &lt;ordner&gt;</code> rechnet es nach.</li>
</ul>
<p>Die Seite wird vom Werkzeug erzeugt und nicht hier gehostet; so trägt sie immer die Regelwerke der Version, die Sie installiert haben.</p>

<h2 id="checks">Was geprüft wird, in dieser Reihenfolge</h2>
<ol>
<li>Größe (höchstens [[max_chars]] Zeichen).</li>
<li>Signatur: RS256, Schlüssel aus dem <code>did:jwk</code>, mindestens 2048 Bit, keine zusätzlichen Kopfzeilen.</li>
<li>Form: Typen, Kontext, Pflichtfelder; der Schlüssel gehört dem Aussteller; die Claims passen zum Nachweis.</li>
<li>Gültigkeitszeitraum, und ob das Regelwerk bekannt ist.</li>
<li>Jedes Ergebnis hat eine Beschreibung und einen Wert; die Zahl der Sitzungen entspricht der Zahl der Belege.</li>
<li>Widerruf, wenn Sie eine Statusliste angeben.</li>
</ol>
<p>Ein selbst ausgestellter Nachweis wird immer mit einer Warnung gemeldet. Das ist Absicht: Sie sagt nur, dass Inhaber und Aussteller dieselbe Person sind.</p>

<h2 id="recount">Nachzählen aus Sitzungsnachweisen und Protokollen</h2>
<p>Mit den Sitzungsnachweisen prüft der Prüfer, dass jeder Beleg vorhanden und vom Aussteller signiert ist, und rechnet alle Ergebnisse daraus neu. Mit den ursprünglichen Sitzungsprotokollen zählt er jeden Sitzungsnachweis aus dem Protokoll nach, dessen SHA-256 passt, ohne die gesalzenen Felder. Das heißt hier „reproduzierbar“: Wer die Protokolle hat, kommt auf dieselben Zahlen.</p>

<h2 id="example">Was ein Nachweis enthält</h2>
<p>Die Werte unten liest das Bauskript dieser Webseite aus der Beispieldatei <code>steerbook.json</code> des Repositorys.</p>
[[c:cred_table]]

<div class="note">
<h2>Was ein grünes Ergebnis bedeutet</h2>
<ul>
<li>Es bedeutet: Der Nachweis ist unverändert, die Signatur gehört zu dem Schlüssel, der darin steht, und die Zahlen passen zu den Belegen, die Sie mitgegeben haben.</li>
<li>Es bedeutet nicht, dass jemand außer dem Inhaber ihn bestätigt hat.</li>
<li>Es beweist nicht, dass das Sitzungsprotokoll selbst echt ist; das Protokoll ist die eigene Datei des Inhabers.</li>
<li>Es bewertet nicht, ob die Aufsicht gut war.</li>
</ul>
</div>

<h2 id="tested">Wie der Prüfer getestet ist</h2>
<p>Der Python-Prüfer und die HTML-Seite führen dieselben Prüfungen aus und sind an denselben Eingaben gegeneinander getestet, im Repository insgesamt [[n_test_files]] Testdateien mit [[n_tests]] Testfunktionen (die HTML-Seite läuft dabei in Node.js). Manipulierte, abgelaufene, noch nicht gültige, mit fremdem Schlüssel signierte und widerrufene Nachweise gehören zu den Fällen. Widerrufen lässt sich ein Nachweis nur, wenn der Inhaber eine Widerrufsliste unter einer eigenen https-Adresse veröffentlicht; sonst bleibt er [[valid_days]] Tage gültig.</p>
<p>Weiter: <a href="[[link:oversight]]">was der Aufsichtsnachweis ist und was nicht</a> · <a href="[[gh:docs/SPEC.md]]">Spezifikation, Abschnitt 6</a></p>
""",
}

P["oversight"] = {
    "title": "Menschliche Aufsicht über KI: was Steerbook nicht ist",
    "desc": "Der Aufsichtsnachweis von Steerbook zählt, wie oft eine Person einen KI-Agenten unterbrochen oder abgelehnt hat. Keine Zertifizierung, kein Nachweis nach KI-VO.",
    "kicker": "Menschliche Aufsicht · KI-Verordnung",
    "h1": "Menschliche Aufsicht über KI-Agenten: was Steerbook zeigt und was nicht",
    "lead": "Steerbook kann zeigen, wie oft eine Person einen KI-Agenten unterbrochen, einen seiner Werkzeugaufrufe abgelehnt oder seinen Vorschlag geändert hat, gezählt aus dem Protokoll des Agenten. Es zeigt nicht, dass die Aufsicht angemessen war, und es ist kein Nachweis nach der KI-Verordnung.",
    "body": """
<h2 id="shows">Was es zeigen kann</h2>
<p>Je Sitzung: wie viele Aufträge Sie getippt, wie oft Sie den Agenten gestoppt, wie viele Werkzeugaufrufe Sie abgelehnt und wie viele Vorschläge Sie vor der Annahme geändert haben. Über viele Sitzungen: dieselben Zählungen aufsummiert, dazu Quoten wie Eingriffe je aktive Stunde. Alles lässt sich von jedem, der das Protokoll hat, daraus neu berechnen.</p>

<h2 id="levels">Der Aufsichtsnachweis</h2>
<p>Der Aufsichtsnachweis hat dasselbe Format wie der Steerbook-Nachweis. Seine Stufe wird aus Ihren Sitzungsnachweisen der letzten [[window_days]] Tage nach öffentlichen Regeln abgeleitet; eine Stufe gilt nur, wenn alle ihre Mindestwerte erreicht sind.</p>
[[c:levels_table]]
<ul>
<li>Eingriffe heißt hier: Eingriffe, Ablehnungen und Übernahmen zusammen.</li>
<li>Eine Quote von null heißt: nie eingegriffen. Dann gibt es keinen Nachweis, egal wie viele Sitzungen vorliegen, und wird Stufe 1 nicht erreicht, wird keiner ausgestellt; <code>steerbook aufsicht</code> sagt, was fehlt.</li>
<li>Es braucht mehrere verschiedene Tage, als Schutz dagegen, alle Sitzungen an einem einzigen Tag zu erzeugen.</li>
<li>Der Nachweis gilt [[valid_days]] Tage.</li>
<li>Die Schwellen sind ein Entwurf und nicht an echten Daten geeicht. Sie sind öffentlich, damit jeder darüber streiten kann.</li>
</ul>
[[c:sup_table]]

<div class="note" id="not">
<h2>Was es nicht ist</h2>
<ul>
<li>Keine Zertifizierung, kein Siegel, keine Erlaubnis, keine Prüfung und kein Kurs.</li>
<li>Kein Nachweis nach Art. 14 oder Art. 26 der KI-Verordnung.</li>
<li>Kein Personenregister und kein Abnahmeprotokoll.</li>
<li>Selbst ausgestellt: Inhaber und Aussteller sind dieselbe Person. Prüfbar ist, dass er unverändert und aus den Protokollen reproduzierbar ist.</li>
</ul>
</div>

<h2 id="limits">Grenzen der Zahlen</h2>
<ul>
<li>Es zählt Ereignisse, nicht Urteilskraft. Wer alles freigibt, erreicht keine Stufe, denn eine Quote von null ergibt keinen Nachweis. Aber die Zahlen allein sagen nicht, ob jemand gelesen hat, was er freigab.</li>
<li>Es beweist nicht, dass das Protokoll echt ist. Es beweist, dass der Nachweis zu den übergebenen Protokollen passt.</li>
<li>Einige Felder sind Heuristiken (Korrekturen, externe Änderungen, Commits, Testläufe). Jeder Sitzungsnachweis listet sie auf.</li>
<li>Heute werden nur Sitzungen von Claude Code gezählt.</li>
</ul>

<h2 id="ai-act">Zur KI-Verordnung</h2>
<p>Art. 14 der Verordnung (EU) 2024/1689 verlangt, dass Hochrisiko-KI-Systeme so gestaltet sind, dass natürliche Personen sie wirksam beaufsichtigen können. Art. 26 regelt Pflichten derer, die solche Systeme einsetzen, darunter die Übertragung der Aufsicht an Personen mit der nötigen Kompetenz, Ausbildung und Befugnis. Ob und wie diese Artikel auf Ihren Fall passen, ist eine Rechtsfrage; Steerbook macht dazu keine Aussage, und nichts auf dieser Webseite ist Rechtsberatung.</p>
<p>Was Steerbook sein kann, wenn jemand danach fragt: eine nachrechenbare Beschreibung dessen, was Sie in Agentensitzungen getan haben, neben Ihrer eigenen Dokumentation. Ob sie etwas gilt, entscheidet, wer fragt, nicht Steerbook.</p>
<p>Siehe auch: <a href="[[link:verify]]">Nachweis prüfen</a> · <a href="[[gh:src/steerbook/regeln/aufsicht-v0.1.yaml]]">das Regelwerk</a> · <a href="[[link:faq]]">Häufige Fragen</a></p>
""",
}

P["trailer"] = {
    "title": "KI-Einsatz im Commit kennzeichnen: Assisted-by-Trailer",
    "desc": "Kennzeichnen Sie KI-Hilfe im Commit mit einem Assisted-by-Trailer und einem Changelog-Absatz aus einem Steerbook-Sitzungsnachweis. Ohne Inhalte der Sitzung.",
    "kicker": "Offenlegung im Commit",
    "h1": "KI-Einsatz im Commit kennzeichnen: der Assisted-by-Trailer",
    "lead": "Manche Projekte verlangen von Beitragenden, zu sagen, wenn ein KI-Werkzeug bei einer Änderung geholfen hat. Steerbook gibt aus einem Sitzungsnachweis den Trailer und einen kurzen Changelog-Absatz aus, mit Zahlen, aber ohne Inhalte der Sitzung.",
    "body": """
<h2 id="usage">Anwendung</h2>
<p><code>steerbook trailer &lt;record.json&gt; [--zusammenfassung]</code> gibt den Trailer aus, mit <code>--zusammenfassung</code> davor einen englischen Changelog-Absatz. Die Ausgabe unten ist das Beispiel des Repositorys, erzeugt aus einem der drei Beispiel-Sitzungsnachweise:</p>
[[c:trailer]]
<ul>
<li><code>Assisted-by:</code> nennt Werkzeug, Version und Modell.</li>
<li><code>Steerbook-Record:</code> ist der eigene, optionale Trailer von Steerbook mit der Nachweis-Kennung, damit ein Prüfer die Zahlen nachschlagen kann. Mit <code>--ohne-record</code> lassen Sie ihn weg.</li>
<li>Das Werkzeug schreibt nie <code>Signed-off-by</code>. Diese Zeile bleibt Ihre.</li>
<li>Der Text enthält nur Zahlen. Keine Aufträge im Wortlaut, keine Pfade, keine Dateinamen.</li>
<li><code>git interpret-trailers --parse</code> liest die Trailer; die Tests prüfen das für drei Nachrichtenformen.</li>
</ul>

<h2 id="auto">Bei jedem Commit automatisch anhängen</h2>
<p><code>steerbook git-hook-install</code> zeigt, was eingerichtet würde; mit <code>--apply</code> schreibt es einen <code>prepare-commit-msg</code>-Haken in das Repository. Danach bekommt jeder <code>git commit</code> den <code>Assisted-by</code>-Trailer der jüngsten Sitzung, die im selben Ordner lief und höchstens 12 Stunden alt ist. Es wird nichts angehängt, wenn es keine solche Sitzung gibt, bei Merge und Squash oder wenn der Trailer schon da ist (ein <code>--amend</code> verdoppelt ihn also nicht). Der Haken hält nie einen Commit auf und überschreibt nie einen Haken, der nicht von Steerbook ist. <code>steerbook git-hook-remove</code> nimmt ihn wieder heraus. <code>steerbook trailer --aktuell</code> zeigt, was angehängt würde.</p>
<p>Zugeordnet wird über den Ordner: Die Sitzung muss in dem Ordner gelaufen sein, in dem <code>git commit</code> läuft, meist die Wurzel des Repositorys.</p>

<h2 id="why">Warum diese Form</h2>
<p>Die KI-Richtlinie des LLVM-Projekts verlangt einen Trailer in der Commit-Nachricht wie <code>Assisted-by: &lt;name of code assistant&gt;</code> und legt das Format des Werts nicht fest. Die Dokumentation des Linux-Kernels zu erzeugten Inhalten nennt keinen festen Trailer und verlangt Offenheit im Changelog: welche Werkzeuge, eine Zusammenfassung der Hilfe und wie getestet wurde. Steerbook bietet beides: den Trailer und einen Absatz mit den Zahlen. Die Quellen stehen in <a href="[[gh:docs/TRAILER.md]]">docs/TRAILER.md</a> (gelesen am 6.11.2026); prüfen Sie die aktuelle Richtlinie Ihres Projekts, sie kann abweichen.</p>

<h2 id="honest">Was es nicht tut</h2>
<ul>
<li>Es entscheidet nicht, ob Ihr Projekt KI-gestützte Änderungen annimmt.</li>
<li>Es bescheinigt weder die Qualität der Änderung noch die Ihrer Durchsicht.</li>
<li>Es liest nur Sitzungen von Claude Code.</li>
</ul>
<p>Weiter: <a href="[[link:how]]">So funktioniert Steerbook</a> · <a href="[[link:oversight]]">was es nicht ist</a></p>
""",
}

P["faq"] = {
    "title": "Steerbook, häufige Fragen: KI-Nachweis, Datenschutz, Grenzen",
    "desc": "Kurze Antworten zu Steerbook: was es zählt, was Ihren Rechner verlässt, welche Werkzeuge es liest, was es nicht ist und wie man einen Nachweis prüft.",
    "kicker": "Häufige Fragen",
    "h1": "Steerbook: häufige Fragen",
    "lead": "Gerade Antworten, auch auf die unbequemen Fragen.",
    "body": "<div class=\"faq\">[[faq]]</div>",
}

L["faq"] = [
    ("Was ist Steerbook?",
     "<p>Open-Source-Software, die aus dem eigenen Protokoll eines KI-Agenten zählt, was eine Person in Sitzungen getan hat (Aufträge, Unterbrechungen, abgelehnte Werkzeugaufrufe, Übernahmen). Sie erzeugt signierte Sitzungsnachweise und Open-Badges-3.0-Nachweise, die jeder prüfen kann. Siehe <a href=\"[[link:how]]\">So funktioniert es</a>.</p>"),
    ("Kann man die Nutzung von KI nachweisen?",
     "<p>Steerbook erkennt nicht, ob etwas von einer KI stammt. Es dokumentiert, was Sie in Sitzungen mit einem Agenten selbst getan haben, gezählt aus Ihrem eigenen Protokoll. Das ist eine nachrechenbare Beschreibung Ihrer Mitarbeit, kein Beweis darüber, wie ein Text oder ein Code entstanden ist.</p>"),
    ("Wie weise ich menschliche Aufsicht über einen KI-Agenten nach?",
     "<p>Mit einem Steerbook-Nachweis oder einem Aufsichtsnachweis, den andere selbst prüfen können. Beides sind Zählungen aus Ihren Protokollen und selbst ausgestellt. <a href=\"[[link:oversight]]\">Hier steht, was das zeigt und was nicht.</a></p>"),
    ("Ist Steerbook eine Zertifizierung oder ein Nachweis nach der KI-Verordnung?",
     "<p>Nein. Es ist keine Zertifizierung, kein Siegel und kein Nachweis nach Art. 14 oder Art. 26 der KI-Verordnung. Die Nachweise sind selbst ausgestellt. <a href=\"[[link:oversight]]\">Was es zeigt und was nicht.</a></p>"),
    ("Was heißt „Human in the loop“ hier?",
     "<p>Dass ein Mensch an den Entscheidungen beteiligt ist. Steerbook entscheidet das nicht, sondern zählt die Stellen einer Sitzung, an denen Handlungen der Person im Protokoll stehen: Aufträge, Unterbrechungen, Ablehnungen, Übernahmen.</p>"),
    ("Welche Daten verlassen meinen Rechner?",
     "<p>Von selbst keine. Steerbook hat keinen Upload und keinen Server. Ein Sitzungsnachweis enthält nur Zählungen, Zeiten und Hashes, mit gesalzenen Verweisen statt Kennungen; nie Aufträge im Wortlaut, Modellausgaben, Pfade oder Dateinamen. Was Sie an andere schicken, bestimmen Sie.</p>"),
    ("Welche KI-Werkzeuge werden unterstützt?",
     "<p>Heute nur Claude Code (JSONL-Sitzungsprotokolle). Ein Leser für Cursor ist nicht gebaut, weil das Sitzungsformat von Cursor nicht öffentlich beschrieben ist und kein Signal für eine Ablehnung enthält. Das Format und ein Korpus mit [[n_cases]] Konformitätsfällen sind offen, damit andere Werkzeuge Leser ergänzen können.</p>"),
    ("Kann jemand die Zahlen fälschen?",
     "<p>Ein Inhaber kann einen signierten Nachweis nicht ändern, ohne dass es auffällt, und wer die Protokolle hat, kann jeden Sitzungsnachweis nachzählen. Das Protokoll ist aber die eigene Datei des Inhabers; Steerbook kann also nicht beweisen, dass es echt ist. Nehmen Sie einen Nachweis als stimmig, reproduzierbar und selbst bescheinigt, nicht als bestätigt.</p>"),
    ("Bewertet es, wie gut ich den Agenten beaufsichtigt habe?",
     "<p>Nein. Es zählt Ereignisse. Die Stufen des Aufsichtsnachweises sind Schwellen auf diesen Zählungen; sie sind ein Entwurf und nicht an echten Daten geeicht.</p>"),
    ("Brauche ich ein Konto oder ein Register?",
     "<p>Nein. Ihr Schlüssel ist ein <code>did:jwk</code> in einer lokalen Wallet; es gibt kein Netzregister, keine Personenliste und kein Abnahmeprotokoll.</p>"),
    ("Wie lange gilt ein Nachweis, und kann man ihn widerrufen?",
     "<p>[[valid_days]] Tage. Widerruf ist optional: Er funktioniert nur, wenn Sie eine W3C Bitstring Status List unter einer eigenen https-Adresse veröffentlichen.</p>"),
    ("Wie prüfe ich einen Nachweis, den ich bekommen habe?",
     "<p>Mit <code>steerbook pruefen</code> oder mit der Prüfseite ohne Netz, die <code>steerbook pruefseite</code> schreibt. Siehe <a href=\"[[link:verify]]\">Nachweis prüfen</a>.</p>"),
    ("Wie kennzeichne ich KI-Hilfe in einem Commit?",
     "<p><code>steerbook trailer</code> gibt einen <code>Assisted-by</code>-Trailer und einen Changelog-Absatz aus. Siehe <a href=\"[[link:trailer]]\">KI-Einsatz im Commit kennzeichnen</a>.</p>"),
    ("Welche Lizenz gilt?",
     "<p>Der Code steht unter Apache-2.0. Spezifikation, Schema, Regelwerke und Korpus stehen unter CC BY 4.0. Den Code gibt es auf <a href=\"[[ghroot]]\">GitHub</a>.</p>"),
    ("Gibt es einen gehosteten Dienst?",
     "<p>Nein. Das Repository enthält ein Werkzeug für die Befehlszeile und eine Prüfseite. Diese Webseite ist Dokumentation.</p>"),
]
