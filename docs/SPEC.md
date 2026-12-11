<!-- SPDX-FileCopyrightText: 2026 irot -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Steerbook — specification v0.1 (draft, 13 Nov 2026)

Status: working draft of a reference implementation, not standardised. Licence of this text, the
JSON schema, the rule sets and the corpus: CC BY 4.0 (code: Apache-2.0). Normative words (MUST,
SHOULD, MAY) as in RFC 2119.

Purpose: let any tool that runs AI agents with a human (coding agents, ERP agents, assistants)
emit a small, privacy-preserving record of what the **human** did in a session — decided,
interrupted, rejected, corrected — so the person can aggregate it into an Open Badges 3.0
credential they own. The records are self-attested and reproducible from the tool's own log; they
are not a certification.

## 1. Session record `steerbook/record/v0.1`

JSON Schema: `src/steerbook/schema/record.schema.json` (JSON Schema 2020-12). All objects are
closed (`additionalProperties: false`). A record MUST NOT contain free text, file paths, file
names, prompts, model output or identifiers from the log; only counts, times, hashes and salted
references.

| Field | Meaning |
|---|---|
| `schema` | `"steerbook/record/v0.1"` |
| `id` | `urn:steerbook:record:` + first 32 hex of SHA-256 over the canonical JSON (§ 4) of the record without `id` and `proof` |
| `tool` | `name` (lowercase id, e.g. `claude-code`), `version`, optional `entrypoint` |
| `models` | distinct model ids seen in the session (≤ 20) |
| `session_ref`, `project_ref` | HMAC-SHA256(salt, `"sitzung:"+session id` / `"projekt:"+working dir`), first 32 hex. The salt is the person's, 32 random bytes, never shared by default |
| `domain` | optional ESCO URI, set by the person, never inferred |
| `started`, `ended` | first and last timestamp in the log, UTC, `YYYY-MM-DDThh:mm:ssZ`; timestamps that fall outside the years 0001–9999 in UTC are ignored; a calendar date that does not exist is invalid |
| `active_seconds` | sum of gaps between consecutive (sorted) timestamps where the gap ≤ 600 s |
| `transcript` | `sha256` and `bytes` of the raw log file, non-empty `lines`, `invalid_lines`, `partial` (reader could not see everything) |
| `human` | see § 2 |
| `agent` | `turns` (distinct assistant messages), `tool_calls` (distinct tool-use ids), `files_written` (distinct target paths of write tools), `policy_blocks` (tool calls blocked by configuration, not by the person), `subagent_calls` |
| `other_prompts` | messages that are not from the person: `peer`, `task_notification`, `scheduled`, `system`, `sdk`, `unknown` |
| `outcome` | `commits` (successful `git commit` commands), `test_runs`, `test_runs_ok` (test commands run, and those without error) |
| `extractor` | `name`, `version`, `reader` (e.g. `claude-code-jsonl/1`), `ruleset_sha256` (SHA-256 of the canonical ruleset) |
| `attestation` | `"self+reproducible"` (only value in v0.1) |
| `heuristic` | list of fields whose value relies on a heuristic for this reader |
| `proof` | optional, § 4 |

Additional rules a validator MUST check: `ended ≥ started`; `active_seconds ≤ ended − started`;
`interventions ≥ interruptions`; `corrections ≤ interruptions + rejections`; `corrections ≤
prompts`; `test_runs_ok ≤ test_runs`; `id` matches the content.

## 2. Human counters

| Counter | Definition |
|---|---|
| `prompts` | messages typed (or images sent) by the person, including messages queued while the agent was working |
| `interventions` | interruptions + messages from the person delivered while the agent was mid-turn |
| `interruptions` | the person stopped the agent |
| `rejections` | tool calls the person refused when asked (distinct tool-use ids) |
| `approvals` | tool calls the person explicitly allowed when asked (not allowed by configuration or hooks) |
| `takeovers` | the person edited the agent's proposed change before accepting it |
| `external_edits` | heuristic: distinct files changed outside the agent during the session (person, formatter or another process) |
| `corrections` | heuristic: a prompt from the person that follows an interruption or a rejection |

Everything from sub-agents (side chains) counts for the agent, never for the person. Messages from
other sessions, schedulers, coordinators or the system are never the person.

### 2.1 Reader `claude-code-jsonl/1` (signals, as counted on 06 and 12 Nov 2026)

Ruleset: `src/steerbook/regeln/extraktor-v0.1.json`. Person prompt: `type=user` with
`turnOrigin=human` (fallback `origin.kind`; without either, plain text not starting with `<`,
marked heuristic); skipped if `isMeta`, `isCompactSummary` or `isSidechain` is `true`.
Interruption: text starting `[Request interrupted by user`. Mid-turn message: attachment
`queued_command` with `origin.kind=human` or `humanTurn=true`. Rejection: `toolDenialKind=
user-rejected`, or a tool result starting `The user doesn't want to proceed with this tool use`,
or `permissionDecision.decision=reject` with `source` `user_permanent`/`user_temporary`.
Policy block: `toolDenialKind` `automode-blocked`, `automode-unavailable`, `permission-rule`.
`cancelled`: not executed, counted nowhere. Approval: `permissionDecision.decision=accept` with a
`user_*` source. Takeover: `toolUseResult.userModified=true`. External edit: attachment
`edited_text_file`. Messages with model `<synthetic>` are neither a model nor a turn.
Format drift is checked with `steerbook struktur` (`docs/STRUKTUR.md`).

A reader MUST NOT crash on any input; malformed lines count as `invalid_lines`. A line longer than 64 MiB is not parsed: it counts as an invalid line (and in `lines`, `bytes` and the hash). No text of a record may contain control characters (U+0000–U+001F, U+007F); note that `$` in Python's `re` also matches before a final newline, which ECMA-262 patterns do not.

## 3. Conformance of a reader

A reader for another tool is conformant for a corpus when it passes all cases of that corpus with
the Prüfstand runner (schema `pruefstand/fall/v1`). The corpus for Claude Code is
`korpus/steerbook-cc`. Same input + same salt + same ruleset MUST give a byte-identical
record (without `proof`).

## 4. Canonical JSON and record proof

Canonical JSON: keys sorted, no whitespace (`,` and `:`), UTF-8, no NaN/Infinity, integers only.
Record proof: `{"type": "steerbook/jws-detached/v1", "kid": "<did:jwk>#0", "jws": "<header>..<sig>"}`
— a JWS with detached payload (RFC 7515 App. F), `alg=RS256`, header exactly `{"alg","kid"}`,
payload = canonical JSON of the record without `proof`. Keys are RSA ≥ 2048 bit, published as
`did:jwk` (no network, no registry). Base64url is strict (RFC 7515 § 2): only the URL-safe alphabet, no padding, and zero unused bits; a decoder MUST reject anything else, so one signature has exactly one valid spelling.

## 5. Credentials (Open Badges 3.0, VC-JWT)

Both credentials are `["VerifiableCredential","OpenBadgeCredential"]` with `@context`
`[https://www.w3.org/ns/credentials/v2, https://purl.imsglobal.org/spec/ob/v3p0/context-3.0.3.json]`,
secured as compact JWS per OB 3.0 § 8.2: header exactly `{"alg":"RS256","kid","typ":"JWT"}`;
payload = credential + `iss`, `jti`, `nbf`, `exp`, `sub`. Issuer = holder = the person's `did:jwk`
(self-issued). Validity 365 days. `evidence[]` lists the session records by `id`.

- **Steerbook** — `achievementType: "ext:Steerbook"`; 16 results, defined with formulas in
  `src/steerbook/regeln/kennzahlen-v0.1.json`; `criteria.id` =
  `urn:steerbook:regeln:kennzahlen-v0.1:<first 32 hex of SHA-256 of the canonical ruleset>`.
  Records are de-duplicated per `session_ref` (most lines wins). An issuer MAY restrict the
  credential to a period: the sessions whose start date (UTC calendar day) lies between two given
  days, both included; `evidence[]` then lists only those records.
- **Aufsichtsnachweis** (supervision) — `achievementType: "ext:Aufsichtsnachweis"`; level 1–3
  derived by the public rules `src/steerbook/regeln/aufsicht-v0.1.yaml` from records of the last
  365 days. No exam, no course, no register of persons, no acceptance record. If level 1 is not
  reached, no credential is issued.
- Optional revocation: W3C Bitstring Status List v1.0 (`BitstringStatusListEntry`, purpose
  `revocation`), only if the person publishes the list at an https URL of their own.

Rates are strings with one decimal, computed with integers and rounded half up.

## 6. Verification

`steerbook pruefen` and the single-file page from `steerbook pruefseite` implement the same checks
in the same order (tested against each other): size ≤ 8 000 000 characters; signature (RS256,
`did:jwk`, key ≥ 2048 bit, no extra headers); form (types, context, required fields); key belongs
to the issuer; claims match the credential; validity window; known ruleset; every result has a
description and a string value; number of sessions = number of evidence entries; self-issued is
reported as a warning; revocation if a status list is given. With records: every evidence record
present, signed by the issuer, and the results recomputed from them. With logs: each record
recounted from the log whose SHA-256 matches (salted fields excluded) — "reproducible".

## 7. What this is not

Not a certification, not evidence under Art. 14 or 26 of the EU AI Act, not a seal, not a receipt
between parties, not a directory of people. Self-issued figures that anyone can recount.
