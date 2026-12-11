# Leser für OpenCode — nicht gebaut (11.12.2026)

Auf diesem Rechner liegt eine echte OpenCode-Datenbank (`~/.local/share/opencode/opencode.db`, SQLite,
2 Sitzungen). Gelesen wurde **nur die Struktur**: Tabellen, Spalten, JSON-Schlüssel, aufgezählte
Werte wie Rolle und Typ. Kein Text, keine Pfade, keine Namen; der Extraktor lief nicht darüber (das
braucht das Ja der Person).

## Was dort steht

- Tabellen `session` (u. a. `parent_id` für Unter-Sitzungen, `agent`, `model`, `time_created`),
  `message` und `part` mit je einer JSON-Spalte `data`, dazu `event` (Zustandsabgleich), `permission`.
- `message.data`: `role` (`user` / `assistant`), `agent`, `time.created`, bei Antworten
  `time.completed`, `finish` (`stop`, `tool-calls`), `modelID`, `tokens`, `path.cwd`.
- `part.data`: `type` (`text`, `reasoning`, `step-start`, `step-finish`, `tool`); bei `tool`:
  `tool` (gesehen: `read`, `bash`), `callID`, `state.status`, `state.input`, `state.metadata.exit`.
- `event.type`: `session.created`, `session.updated`, `message.updated`, `message.part.updated`
  (Nachführung der Zustände, keine Entscheidungen der Person).
- `permission`: leer; nach Spalten (`action`, `resource`, je Projekt) dauerhafte Regeln, keine
  Entscheidungen je Aufruf.

## Warum noch kein Leser

Zählbar wären: Aufträge der Person (`role = user`), Züge, Werkzeugaufrufe, Modelle, Zeiten, Commits
und Testläufe aus `bash` (mit `state.metadata.exit`). **Nicht** beobachtbar sind in dieser
Stichprobe die Signale, um die es bei Steerbook geht: Ablehnung, Genehmigung, Unterbrechung,
Übernahme. Ein Leser müsste dafür 0 melden, und 0 sähe aus wie «nie eingegriffen». Das wäre
irreführend, genau wie bei Cursor (`CURSOR.md`).

## Was es vorher bräuchte

1. Ein Weg, **nicht beobachtbare Zählungen zu kennzeichnen** (etwa ein Feld `unobserved` im
   Sitzungsnachweis mit den betroffenen Zählern), und die Regel, dass Sitzungen ohne beobachtbare
   Eingriffssignale weder in den Steerbook- noch in den Aufsichtsnachweis eingehen. Das ist eine
   Änderung von Schema, Prüfern (Python und Seite) und Regelwerk, also eine eigene Runde.
2. Eine echte Sitzung mit einer Ablehnung oder Unterbrechung, um die Zeichen dafür zu sehen
   (OpenCode wird sie irgendwo festhalten; in dieser Stichprobe kam beides nicht vor).
3. Für die Wiederholbarkeit ein Hash über den **Inhalt einer Sitzung** statt über eine Datei: eine
   SQLite-Datei enthält viele Sitzungen und ändert sich bei jeder.
