# Hook in Claude Code einrichten

Der Hook ist eine dauerhafte Einstellung der Person und wird **nie von allein** eingetragen. Ein
Befehl zeigt zuerst, was er täte, und schreibt erst mit `--apply`:

```bash
steerbook hook-install            # zeigt nur, schreibt nichts
steerbook hook-install --apply    # trägt ihn in ~/.claude/settings.json ein
steerbook hook-remove --apply     # nimmt genau diesen Eintrag wieder heraus
steerbook status                  # Zeile «Hook:» zeigt, ob er eingetragen ist
```

- Es wird nur der eigene Eintrag hinzugefügt oder entfernt; alle anderen Einstellungen und Hooks
  bleiben. Die bisherige Datei bleibt als `settings.json.steerbook-sicherung`. Ein zweites
  `hook-install` ändert nichts. Eine kaputte Einstellungsdatei wird nie überschrieben.
- Mit `--settings <datei>` lässt sich eine andere Einstellungsdatei nehmen (etwa die eines
  Projekts: `.claude/settings.json`), mit `--command` ein anderer Befehl.
- Der Eintrag sieht so aus (Befehl: dieses `steerbook` samt seinem Python):

```json
{
  "hooks": {
    "SessionEnd": [
      {"hooks": [{"type": "command",
                  "command": "/PFAD/ZU/steerbook/.venv/bin/steerbook hook-sessionend",
                  "timeout": 5}]}
    ]
  }
}
```

- Der Hook liest das JSON von Claude Code (`session_id`, `transcript_path`, `reason` …), schreibt eine
  Zeile in `~/.steerbook/warteschlange.jsonl` und startet `steerbook abarbeiten` im Hintergrund.
  Gemessen: unter 1 s bei einem Protokoll von 50 MB (`tests/test_hook.py`), weil er das Protokoll
  nicht liest und weder jsonschema noch cryptography lädt.
- Claude Code gibt SessionEnd-Hooks standardmäßig 1,5 s (Dokumentation `code.claude.com/docs/en/hooks`,
  gelesen 06.11.2026). Fehler im Hook enden immer mit Code 0: der Sitzungsabschluss wird nie gestört.
- Nachweise liegen in `~/.steerbook/records/<session_ref>.json`, einer je Sitzung; eine fortgesetzte
  Sitzung mit längerem Protokoll ersetzt den älteren Nachweis.
- Was nicht geht (Protokoll fehlt oder unlesbar, keine Sitzung darin, Wallet kaputt, unerwarteter
  Fehler), steht mit Grund und Sitzungs-ID, nie mit Inhalt, in `~/.steerbook/fehler.jsonl`: der
  Hintergrundlauf hat keine Ausgabe. Ein Eintrag, der nicht geht, hält die dahinter nicht auf.
  `steerbook status` zeigt, ob Sitzungen ankommen und wie viele Fehler es gibt (nur lesen);
  `steerbook abarbeiten` meldet sie mit Code 1.
- Ohne Hook: `steerbook extract <protokoll.jsonl>` von Hand.
