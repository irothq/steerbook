# Formatdrift prüfen

Claude Code ändert sein Protokoll ohne Ankündigung (06.11.: Version 2.1.257; 12.11.: bis 2.1.309).
`steerbook struktur <ordner|dateien>` zählt nur die Werte der Felder, von denen die Zählung abhängt
(`regeln/struktur-claude-code-v0.1.json`), und endet mit Code 1, wenn dort ein unbekannter Wert
steht (Code 2, wenn gar keine Protokolle gefunden wurden: nichts geprüft ist keine «keine Drift»). Ausgegeben werden nur Zählungen und kurze Kennwerte; alles andere als «<anderer Wert>».

Befund 12.11.2026 auf echten Protokollen der Versionen 2.1.266–2.1.309 (nur Struktur): neuer
Wert `origin.kind = "coordinator"`, immer mit `isMeta: true`. Die Zählung war richtig (isMeta wird übersprungen); zur
Sicherheit gilt `coordinator` jetzt als `system`, nie als Person (Korpusfall 0026). Danach: keine
Drift.

Vor jeder neuen Steerbook-Version: `steerbook struktur ~/.claude/projects` laufen lassen; bei
Code 1 den neuen Wert einordnen, einen Korpusfall schreiben, das Regelwerk anpassen.

Hinweis: Unteragenten schreiben eigene Dateien (Unterordner). Der Hook bekommt nur das
Hauptprotokoll; deren Werkzeugaufrufe fehlen in `agent.tool_calls` (menschliche Mitarbeit
steht ohnehin im Hauptprotokoll).
