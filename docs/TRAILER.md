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

## Bei jedem Commit automatisch (Block 17)

```bash
steerbook trailer --aktuell            # zeigt, was angehängt würde (jüngste Sitzung dieses Ordners)
steerbook git-hook-install             # zeigt nur
steerbook git-hook-install --apply     # schreibt .git/hooks/prepare-commit-msg
steerbook git-hook-remove --apply      # nimmt genau diesen Haken wieder heraus
```

- Zugeordnet wird über den **Ordner**: der Nachweis trägt `project_ref`, den gesalzenen Verweis auf
  den Arbeitsordner der Sitzung; der Haken rechnet ihn für den Ordner, in dem `git commit` läuft
  (auch als aufgelöster Pfad bei Symlinks), und nimmt die jüngste Sitzung, die höchstens 12 Stunden
  zurück endete (`--max-alter`). Lief Claude Code in einem Unterordner des Repositorys, passt sie nicht.
- Angehängt wird mit `git interpret-trailers --in-place --if-exists doNothing`: vor die
  Kommentarzeilen, nie doppelt (auch nicht bei `--amend`), nichts bei `merge` und `squash`.
- Der Haken hält nie einen Commit auf (jeder Fehler endet still mit Code 0), legt nie eine Wallet an
  und überschreibt nie einen fremden `prepare-commit-msg`-Haken; `core.hooksPath` wird beachtet.
