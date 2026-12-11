# irot Steerbook

Evidence of real human contribution in AI agent sessions — counted from the agent's own session
log, kept by the person, verifiable by anyone.

Three levels, bottom to top:

1. **Session record** (`steerbook/record/v0.1`): per session only counts, times and hashes — no
   text, no paths, no file names. Created on the person's machine, signed by them, reproducible
   from the log.
2. **Steerbook credential**: an Open Badges 3.0 `OpenBadgeCredential` (VC-JWT, RS256) over many
   session records, with 16 metrics (`regeln/kennzahlen-v0.1.json`).
3. **Supervision credential** (`Aufsichtsnachweis`): same form, derived by public rules
   (`regeln/aufsicht-v0.1.yaml`). No exam, no course, no register of people, no acceptance record.

What it is not: not a certification, not evidence under Art. 14 or 26 of the EU AI Act, not a
seal. The credentials are self-issued; what can be checked is that they are unchanged and
reproducible from the logs.

Reader available today: Claude Code (JSONL session logs). The format and the conformance corpus
are open so other tools can add their own reader (`docs/SPEC.md`).

## Install and commands

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
```

| Command | What for |
|---|---|
| `steerbook extract <log.jsonl>` | session record from a Claude Code log |
| `steerbook hook-install` / `hook-remove` | add or remove the hook in Claude Code's settings (shows first, writes only with `--apply`) |
| `steerbook hook-sessionend` | the hook itself (`docs/HOOK.md`) |
| `steerbook status` | overview (read-only): wallet, records, queue, errors — are sessions arriving? |
| `steerbook abarbeiten` | queue → signed session records in `~/.steerbook/records/` |
| `steerbook wallet` | create/show the wallet (`did:jwk`) |
| `steerbook ausstellen -o steerbook.jwt [--von DATE] [--bis DATE]` | Steerbook credential, optionally for a period (sessions starting on those days, UTC, both included) |
| `steerbook aufsicht -o aufsicht.jwt` | supervision credential (or what is missing for level 1) |
| `steerbook pruefen <file.jwt> [--records …] [--protokolle …]` | verify, optionally recount from logs |
| `steerbook pruefseite -o verify.html` | verification page: one HTML file, no network |
| `steerbook trailer <record.json> [--zusammenfassung]` | `Assisted-by` trailer + changelog paragraph (`docs/TRAILER.md`); `--aktuell`: the latest session of this folder |
| `steerbook git-hook-install` / `git-hook-remove` | git hook that adds `Assisted-by` to every commit (shows first, writes only with `--apply`) |
| `steerbook struktur <folder>` | format drift: unknown values in counted fields (counts only) |
| `steerbook widerrufen <index>` / `steerbook statusliste` | revocation (W3C Bitstring Status List) |
| `steerbook pruefstand-adapter` | system under test for the Conformbench runner (corpus `korpus/steerbook-cc`) |

Command names, CLI output and most internal documents are still in German; the specification
(`docs/SPEC.md`) is in English.

## Documents

- Specification for other tools: `docs/SPEC.md`
- Examples: `beispiele/` (regenerate with `beispiele/erzeugen.py`)
- Conformance corpus (Conformbench schema `pruefstand/fall/v1`): `korpus/steerbook-cc/`
- Tests and the log of deliberate failures: `docs/PRUEBAS.md`
- Format drift: `docs/STRUKTUR.md` · Cursor and OpenCode (not built, and why): `docs/CURSOR.md`, `docs/OPENCODE.md`

## Tests

```bash
.venv/bin/python -m pytest -q
```

Needs Node.js 22 (`node`): the HTML verifier is run against the Python verifier. Ten tests
validate against the official Open Badges 3.0 JSON schema of 1EdTech, which is not redistributed
here; fetch it once as described in `tests/daten/ob3/HERKUNFT.md`, otherwise those ten are
skipped.

## Licence

- Code: Apache-2.0 (`LICENSE`).
- Specification, JSON schema, rule sets, corpus and examples: CC BY 4.0
  (`LICENSES/CC-BY-4.0.txt`).
- Copied Conformbench schemas in `tests/daten/pruefstand/`: CC0-1.0.

File-by-file details in `REUSE.toml` and the SPDX headers.

A product of irot · © 2026 irot
