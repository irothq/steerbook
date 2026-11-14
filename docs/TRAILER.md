# Angaben für Commit-Nachrichten

`steerbook trailer <record.json> [--zusammenfassung]` gibt aus:

```
Tool use: claude-code 2.1.257 (claude-opus-5-5), 55 tool calls by the agent. Human input: 6 prompts, …

Assisted-by: claude-code 2.1.257 (claude-opus-5-5)
Steerbook-Record: urn:steerbook:record:…
```

Quellen (gelesen 06.11.2026):

- LLVM, *AI Tool Use Policy* (llvm.org/docs/AIToolPolicy.html): «use a commit message trailer
  like `Assisted-by: <name of code assistant>`». Format des Werts nicht festgelegt.
- Linux, `Documentation/process/generated-content.rst` (Hauptzweig): kein fester Trailer;
  Offenheit im Changelog (welche Werkzeuge, Zusammenfassung der Hilfe, wie getestet).
  `coding-assistants.rst`: KI-Agenten setzen nie `Signed-off-by`. Ein früher genannter
  Kernel-Trailer `Assisted-by: AGENT:MODEL` steht dort heute nicht (nicht gefunden).
- `draft-morrison-identity-attributed-commits-01` (Einzelentwurf, 05.2026): nicht benutzt.

`Steerbook-Record:` ist ein eigener Trailer und optional (`--ohne-record`). `Signed-off-by` setzt
das Werkzeug nie.
