# Leser für Cursor — nicht gebaut (Block 8, 06.11.2026)

Entscheidung: kein Leser in dieser Runde. Gründe:

1. **Kein öffentliches Format.** Cursor-CLI legt Sitzungen als SQLite ab
   (`~/.cursor/chats/<md5(arbeitsordner)>/<sitzung>/store.db`, Tabellen `blobs` und `meta`).
   Beschrieben nur durch Nachbau eines Dritten (Crate `txcript`, `docs/formats/cursor.md`,
   beobachtet an `cursor-agent` 2026.06.26, `schemaVersion: 1`). Ältere Angaben (Foren) nennen
   `~/.cursor/projects/*/agent-transcripts/*.jsonl` ohne Werkzeugergebnisse.
2. **Keine Ablehnung erkennbar.** Es gibt nur `isError` am Werkzeugergebnis; ob die Person
   abgelehnt hat, steht nirgends. `human.rejections`, `approvals`, `takeovers` wären immer 0
   oder geraten.
3. **Keine echte Sitzung zum Prüfen.** Auf diesem Rechner gibt es kein `~/.cursor`. Ein Leser
   nur nach fremder Beschreibung würde lediglich die eigene Lesart prüfen.

Was sich übertragen ließe (Feldnamen laut `txcript`): `role` user/assistant/tool, Text der
Person in `<user_query>…</user_query>`, eingeschobener Kontext in `<user_info>` (keine Eingabe
der Person), Werkzeugaufrufe `tool-call` mit `toolCallId`/`toolName`/`args`, Ergebnisse mit
`isError`, Zeit `createdAt` (ms), Modell `providerOptions.cursor.modelName`.

Was es bräuchte: eine echte Cursor-Sitzung (mit Ja der Person, nur lokal) oder eine
veröffentlichte Formatbeschreibung von Cursor. Dann: `reader: cursor-sqlite/1`,
`transcript.partial: true`, Zählungen ohne Ablehnungen, eigener Korpus `steerbook-cursor`.
GitHub Copilot: kein lokales Protokoll bekannt (Stand Plan Phase 1).
