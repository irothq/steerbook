# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: CC-BY-4.0
# English texts (x-default). Numbers are tokens [[...]] filled by build.py from the repository.
L = {
    "code": "en", "hreflang": "en", "locale": "en_US", "name": "English", "short": "en",
    "slugs": {"how": "how-it-works", "verify": "verify-credential", "oversight": "human-oversight-ai-act",
              "trailer": "assisted-by-commit-trailer", "faq": "faq"},
    "nav": {"home": "Home", "how": "How it works", "verify": "Verify a credential",
            "oversight": "Human oversight", "trailer": "Assisted-by trailer", "faq": "FAQ"},
    "root_desc": "Open-source evidence of human oversight in AI agent sessions. Choose your language.",
    "feature_list": [
        "Signed session records with only counts, times and hashes",
        "Open Badges 3.0 credentials over many sessions",
        "Supervision credential derived by public rules",
        "Offline verification page and command-line verifier",
        "Assisted-by commit trailer",
        "Conformance corpus and English specification",
    ],
    "ui": {
        "skip": "Skip to content", "nav_label": "Main", "lang_label": "Language", "footer_label": "Footer",
        "code": "Source code on GitHub", "imprint": "Imprint", "privacy": "Privacy",
        "licence": "Code: Apache-2.0. Specification, schema, rules and corpus: CC BY 4.0.",
        "product": "A product of irot",
        "not_cert": "Steerbook is not a certification and not evidence under the EU AI Act.",
        "facts": {"metrics": "metrics", "cases": "conformance cases", "tests": "test functions",
                  "commands": "commands", "levels": "levels"},
        "rec": {"caption": "Three example session records from the repository (synthetic sessions, throwaway key)",
                "record": "Record", "prompts": "Prompts", "interruptions": "Interrupted",
                "rejections": "Rejected", "corrections": "Corrections", "tool_calls": "Tool calls",
                "tests": "Tests ok / run"},
        "cred": {"caption": "Steerbook credential over these three records (real example file)",
                 "metric": "Metric", "value": "Value"},
        "supcred": {"caption": "Supervision credential over {n} invented sessions that reach exactly level 1 (real example file)",
                    "metric": "Measure", "value": "Value"},
        "levels": {"caption": "Minimum values per level (rule set aufsicht-v0.1, draft thresholds)",
                   "measure": "Measure", "level": "Level"},
        "cmds": {"caption": "Command-line tool", "cmd": "Command", "what": "What it does"},
    },
    "metrics": {
        "sitzungen": "Sessions", "aktive_stunden": "Active hours", "auftraege": "Prompts by the person",
        "eingriffe": "Mid-turn interventions", "unterbrechungen": "Interruptions",
        "ablehnungen": "Rejected tool calls", "korrekturen": "Corrections",
        "uebernahmen": "Takeovers (proposal changed before accepting)",
        "werkzeugaufrufe": "Tool calls by the agent", "testlaeufe": "Test runs", "commits": "Commits",
        "korrekturquote": "Correction rate", "ablehnungsquote": "Rejection rate",
        "eingriffe_je_stunde": "Interventions per active hour", "werkzeuge": "Distinct agent tools",
        "modelle": "Distinct models",
    },
    "sup_metrics": {
        "stufe": "Level reached", "sitzungen": "Sessions", "tage": "Distinct days with a session",
        "aktive_stunden": "Active hours", "auftraege": "Prompts by the person",
        "eingriffe": "Interventions, rejections and takeovers", "eingriffsquote": "Intervention rate",
        "modelle": "Distinct models",
    },
    "commands": {
        "extract": "Session record from a Claude Code log",
        "pruefstand-adapter": "System under test for the Conformbench runner (conformance corpus)",
        "hook-sessionend": "Hook for Claude Code's SessionEnd event (not installed automatically)",
        "abarbeiten": "Turn the queue into signed session records",
        "hook-install": "Add the hook to Claude Code's settings (shows what it would do; writes only with --apply)",
        "hook-remove": "Remove only this hook from Claude Code's settings (shows first; writes only with --apply)",
        "status": "Read-only overview: wallet, records, queue, errors; are sessions arriving?",
        "wallet": "Create or show the wallet (did:jwk)",
        "ausstellen": "Issue the Steerbook credential",
        "aufsicht": "Derive the supervision credential by the public rules, or say what is missing",
        "trailer": "Assisted-by trailer and changelog paragraph for a commit",
        "commit-trailer": "The git hook itself: adds Assisted-by from the latest session of this folder to the commit message (never blocks a commit)",
        "git-hook-install": "Set up a git hook that adds the Assisted-by trailer to every commit (shows first; writes only with --apply)",
        "git-hook-remove": "Remove only that git hook (shows first; writes only with --apply)",
        "struktur": "Check for log format drift (counts only; exit code 1 on drift)",
        "widerrufen": "Mark a status entry as revoked",
        "statusliste": "Write the revocation list (W3C Bitstring Status List)",
        "pruefen": "Verify a credential; optionally recount from records and logs",
        "pruefseite": "Write the verification page (one HTML file, no network)",
    },
    "pages": {},
    "faq": [],
}

P = L["pages"]

P["home"] = {
    "title": "Steerbook: evidence of human oversight of AI agents",
    "desc": "Open-source Steerbook turns AI agent session logs into signed counts of what you decided, stopped and rejected, with credentials anyone can verify offline.",
    "kicker": "Open source · irot Steerbook",
    "h1": "Evidence of human oversight in AI agent sessions",
    "lead": "irot Steerbook counts what you decided, interrupted, rejected and corrected in a session with an AI agent. It reads the agent's own log, keeps only counts, times and hashes, and turns them into signed records and Open Badges credentials that anyone can verify.",
    "body": """
<div class="cta"><a class="btn" href="[[link:how]]">How it works</a><a class="btn alt" href="[[ghroot]]">Source code on GitHub</a></div>
[[c:facts]]

<h2 id="problem">The problem</h2>
<p>More and more open-source projects, employers and clients ask people to say how they used AI tools. “I reviewed everything” is easy to write and hard to check. Yet the agent's own session log already records, line by line, what you typed, when you stopped the agent and which tool calls you refused. Steerbook counts exactly that, and nothing else.</p>
<p>“Human in the loop” stops being a claim and becomes a count. Today Steerbook reads the session logs of Claude Code. The record format is open, so other tools can add their own readers.</p>

<h2 id="levels">Three levels, each one checkable</h2>
<div class="cards">
<div class="card"><span class="n">1</span><h3>Session record</h3><p>One small JSON file per session (<code>[[schema_id]]</code>) with only counts, times and hashes: no text, no paths, no file names. Created on your machine, signed with your key, reproducible from the log.</p></div>
<div class="card"><span class="n">2</span><h3>Steerbook credential</h3><p>An Open Badges 3.0 credential (VC-JWT, RS256) over many records, with [[n_metrics]] metrics such as prompts, interruptions, rejected tool calls and corrections.</p></div>
<div class="card"><span class="n">3</span><h3>Supervision credential</h3><p>The same format, derived by <a href="[[link:oversight]]#levels">public rules</a>. No exam, no course, no register of people, no acceptance record.</p></div>
</div>

<h2 id="for-whom">Who it is for</h2>
<ul>
<li><strong>Developers who must disclose AI use.</strong> Some projects ask for an <code>Assisted-by</code> trailer in the commit message. Steerbook prints it, with counts you can back up. <a href="[[link:trailer]]">The Assisted-by trailer</a></li>
<li><strong>Teams that supervise agents.</strong> One shared definition of what counts as a prompt, an interruption or a rejection, tested against a public corpus of [[n_cases]] cases. Nothing leaves the machine unless you send it.</li>
<li><strong>People who want a portable record of their supervision work.</strong> The credential sits in your own wallet. No account, no registry, no server in between.</li>
</ul>

<h2 id="example">A real example</h2>
<p>These numbers are read from the repository's own example files by the build script of this site: three synthetic sessions from the conformance corpus, signed with a throwaway key.</p>
[[c:rec_table]]
<p>Over these records the Steerbook credential reports: sessions [[ex_sessions]], prompts by the person [[ex_prompts]], interruptions [[ex_interruptions]], rejected tool calls [[ex_rejections]], tool calls by the agent [[ex_tool_calls]]. For one session, <code>steerbook trailer</code> prints this for the commit message:</p>
[[c:trailer]]

<div class="note" id="not">
<h2>What it is not</h2>
<ul>
<li>Not a certification, not a seal.</li>
<li>Not evidence under Art. 14 or Art. 26 of the EU AI Act. <a href="[[link:oversight]]">Why not</a></li>
<li>Not a register of people and not an acceptance record.</li>
<li>Credentials are self-issued. What can be checked is that they are unchanged and reproducible from the logs.</li>
</ul>
</div>

<h2 id="open">Open, and honest about its limits</h2>
<p>Code under Apache-2.0; specification, schema, rules and corpus under CC BY 4.0. The <a href="[[gh:docs/SPEC.md]]">specification</a> ([[spec_version]], draft of [[spec_date]]) is in English. The repository holds [[n_tests]] test functions in [[n_test_files]] files and a conformance corpus of [[n_cases]] synthetic cases.</p>
<p>Only the Claude Code reader exists. A Cursor reader is not built: its session format is not publicly specified and there is no signal for a rejection. <a href="[[gh:docs/CURSOR.md]]">The reasons are written down</a>. The command names and most messages of the tool are still German.</p>
<p><a href="[[link:verify]]">Verify a credential</a> · <a href="[[link:faq]]">Frequently asked questions</a></p>
""",
}

P["how"] = {
    "title": "How Steerbook works: from session log to credential",
    "desc": "Step by step: Steerbook reads your agent's session log, writes a signed record of counts and hashes, and issues an Open Badges 3.0 credential you own.",
    "kicker": "How it works",
    "h1": "How Steerbook turns a session log into a credential",
    "lead": "Six steps, all on your machine. The only thing that ever leaves it is what you choose to share: a signed credential, a record or a commit trailer.",
    "body": """
<h2 id="steps">The steps</h2>
<ol class="steps">
<li><strong>Your agent writes its log.</strong> Claude Code stores each session as a JSONL file. Steerbook does not change how that works.</li>
<li><strong>A hook queues the session (optional).</strong> <code>steerbook hook-sessionend</code> runs when a Claude Code session ends, adds one line to a queue and starts the processing in the background. It is never installed automatically: it is a permanent setting and needs your yes. <code>steerbook hook-install</code> shows what it would add to your Claude Code settings and writes only with <code>--apply</code>; <code>steerbook hook-remove</code> takes exactly that entry out again. It does not read the log, so it stays fast; the tests measure under one second on a 50 MB log. Without the hook, run <code>steerbook extract &lt;log.jsonl&gt;</code> by hand.</li>
<li><strong>The queue becomes signed records.</strong> <code>steerbook abarbeiten</code> (the hook starts it; you can also run it by hand) writes one record per session into <code>~/.steerbook/records/</code>.  A continued session with a longer log replaces its older record. Anything that cannot be processed is written, with a reason but never with content, to <code>~/.steerbook/fehler.jsonl</code>; <code>steerbook status</code> shows whether sessions arrive.</li>
<li><strong>You issue the credential.</strong> <code>steerbook ausstellen -o steerbook.jwt</code> aggregates the records into an Open Badges 3.0 credential with [[n_metrics]] metrics. It is valid for [[valid_days]] days and lists the records as evidence.</li>
<li><strong>Optionally, the supervision credential.</strong> <code>steerbook aufsicht -o aufsicht.jwt</code> applies the <a href="[[link:oversight]]#levels">public rules</a>, or tells you what is missing for level 1.</li>
<li><strong>Anyone verifies it.</strong> With <code>steerbook pruefen</code> or with a single HTML page that needs no network. <a href="[[link:verify]]">Verify a credential</a></li>
</ol>

<h2 id="record">What a session record contains</h2>
<ul>
<li>Tool name and version, the model ids seen in the session.</li>
<li>Start, end and active seconds (the sum of gaps between log entries that are 600 seconds or shorter).</li>
<li>Two salted references (session and project) that only you can recompute, because the salt is yours.</li>
<li>SHA-256 hash and size of the raw log file, so the record can be tied to the log it came from.</li>
<li>Counters for the person, the agent and the outcome (commits, test runs).</li>
<li>The version and hash of the rule set that did the counting, and the list of fields that rely on a heuristic.</li>
</ul>
<p>It contains no prompts, no model output, no paths and no file names. Every object in the schema is closed, so nothing else can slip in.</p>

<h2 id="human">What counts as the person</h2>
<ul>
<li><strong>Prompts</strong>: messages you typed, including messages queued while the agent was working.</li>
<li><strong>Interruptions</strong>: you stopped the agent. <strong>Interventions</strong>: interruptions plus your messages delivered mid-turn.</li>
<li><strong>Rejections</strong>: tool calls you refused when asked. <strong>Approvals</strong>: tool calls you explicitly allowed when asked.</li>
<li><strong>Takeovers</strong>: you edited the agent's proposed change before accepting it.</li>
<li><strong>Corrections</strong> and <strong>external edits</strong> are heuristics and are marked as such in every record.</li>
</ul>
<p>Everything done by sub-agents counts for the agent, never for you. Messages from other sessions, schedulers, coordinators or the system are never counted as the person.</p>

<h2 id="metrics">The [[n_metrics]] metrics</h2>
[[c:metric_list]]
<p>Each metric has a public formula. Rates are written with one decimal, computed with integers and rounded half up. The rule set is identified in the credential by its hash.</p>

<h2 id="commands">The command-line tool</h2>
[[c:commands]]
<p>Install from a clone of the repository with Python [[python]] or newer: <code>python3 -m venv .venv &amp;&amp; .venv/bin/pip install -e .</code> The command names and most messages are still German; the specification is in English.</p>

<h2 id="limits">Limits you should know</h2>
<ul>
<li>Only Claude Code logs can be read today. The Cursor reader is not built, and the format is open so others can add readers.</li>
<li>Claude Code changes its log format without notice. <code>steerbook struktur</code> reports unknown values in the fields the counting depends on (exit code 1), so drift is noticed instead of silently miscounted.</li>
<li>The hook only receives the main log. Tool calls made by sub-agents are missing from the agent's tool-call count; your own messages are in the main log anyway.</li>
</ul>
<p>More: <a href="[[gh:docs/SPEC.md]]">specification</a>, <a href="[[gh:docs/HOOK.md]]">hook setup</a>, <a href="[[gh:docs/STRUKTUR.md]]">format drift</a>.</p>
""",
}

P["verify"] = {
    "title": "Verify a Steerbook credential offline, no upload",
    "desc": "Check a Steerbook credential with one HTML file that needs no network, or with the command line, and recount the numbers from the records and session logs.",
    "kicker": "Verification",
    "h1": "Verify a Steerbook credential offline",
    "lead": "Whoever receives a credential can check it without trusting the person who sent it, and without sending it anywhere. This website does not run a verifier and uploads nothing.",
    "body": """
<h2 id="ways">Two ways to verify</h2>
<ul>
<li><strong>The verification page.</strong> <code>steerbook pruefseite -o verify.html</code> writes one HTML file with the checks and the known rule sets built in. It loads nothing from the network. Open it in a browser, paste the credential or load the file, and optionally add a revocation list. Signature checking uses the browser's WebCrypto, which works from a local file or from https. The wording on that page is German today.</li>
<li><strong>The command line.</strong> <code>steerbook pruefen steerbook.jwt</code> runs the same checks in the same order. Add <code>--records &lt;folder&gt;</code> and <code>--protokolle &lt;folder&gt;</code> to recount.</li>
</ul>
<p>The page is generated by the tool rather than hosted here, so it always carries the rule sets of the version you installed.</p>

<h2 id="checks">What is checked, in this order</h2>
<ol>
<li>Size (at most [[max_chars]] characters).</li>
<li>Signature: RS256, key from the <code>did:jwk</code>, at least 2048 bit, no extra headers.</li>
<li>Form: types, context, required fields; the key belongs to the issuer; the claims match the credential.</li>
<li>Validity window, and that the rule set is a known one.</li>
<li>Every result has a description and a value; the number of sessions equals the number of evidence entries.</li>
<li>Revocation, if you provide a status list.</li>
</ol>
<p>A self-issued credential is always reported with a warning. That is on purpose: it says only that the holder and the issuer are the same person.</p>

<h2 id="recount">Recounting from records and logs</h2>
<p>With the records, the verifier checks that every evidence record is present and signed by the issuer, and recomputes all results from them. With the original session logs it recounts each record from the log whose SHA-256 matches, leaving out the salted fields. That is what "reproducible" means here: a third party holding the logs gets the same numbers.</p>

<h2 id="example">What a credential contains</h2>
<p>The values below are read from the repository's example file <code>steerbook.json</code> when this site is built.</p>
[[c:cred_table]]

<div class="note">
<h2>What a green result means</h2>
<ul>
<li>It means: the credential is unchanged, the signature belongs to the key named in it, and the numbers are consistent with the evidence you supplied.</li>
<li>It does not mean that anyone other than the holder confirmed it.</li>
<li>It does not prove that the session log itself is genuine; the log is the holder's own file.</li>
<li>It does not judge whether the oversight was good.</li>
</ul>
</div>

<h2 id="tested">How the verifier is tested</h2>
<p>The Python verifier and the HTML page run the same checks and are tested against each other on the same inputs, including [[n_test_files]] test files with [[n_tests]] test functions overall (the HTML page is run in Node.js). Tampered, expired, not-yet-valid, foreign-key and revoked credentials are among the cases. A credential can be revoked only if its holder publishes a revocation list at an https address of their own; otherwise it stays valid for [[valid_days]] days.</p>
<p>Next: <a href="[[link:oversight]]">what the supervision credential is and is not</a> · <a href="[[gh:docs/SPEC.md]]">specification, section 6</a></p>
""",
}

P["oversight"] = {
    "title": "Human oversight of AI: what Steerbook is not (AI Act)",
    "desc": "The Steerbook supervision credential counts how often a person interrupted, rejected or took over an AI agent. It is not a certification or AI Act evidence.",
    "kicker": "Human oversight · EU AI Act",
    "h1": "Human oversight of AI agents: what Steerbook shows and what it does not",
    "lead": "Steerbook can show how often a person interrupted an AI agent, refused one of its tool calls or changed its proposal, counted from the agent's own log. It does not show that the oversight was adequate, and it is not evidence under the EU AI Act.",
    "body": """
<h2 id="shows">What it can show</h2>
<p>For each session: how many prompts you typed, how often you stopped the agent, how many tool calls you rejected, how many proposals you changed before accepting them. Across sessions: the same counts summed up, plus rates such as interventions per active hour. All of it is recomputable from the log by anyone who has the log.</p>

<h2 id="levels">The supervision credential</h2>
<p>The supervision credential (in the code and in the data still called <em>Aufsichtsnachweis</em>) uses the same format as the Steerbook credential. Its level is derived from your records of the last [[window_days]] days by public rules; a level counts only if all of its minimum values are reached.</p>
[[c:levels_table]]
<ul>
<li>Interventions here means interventions, rejections and takeovers together.</li>
<li>A rate of zero means you never intervened. Then there is no credential, however many sessions there are, and if level 1 is not reached none is issued; <code>steerbook aufsicht</code> says what is missing.</li>
<li>Several distinct days are required, as a guard against producing all sessions on a single day.</li>
<li>The credential is valid for [[valid_days]] days.</li>
<li>The thresholds are a draft and are not calibrated on real data. They are public so that anyone can argue with them.</li>
</ul>
[[c:sup_table]]

<div class="note" id="not">
<h2>What it is not</h2>
<ul>
<li>Not a certification, not a seal, not a permission, not an exam and not a course.</li>
<li>Not evidence under Art. 14 or Art. 26 of the EU AI Act.</li>
<li>Not a register of people and not an acceptance record.</li>
<li>Self-issued: the holder and the issuer are the same person. What can be checked is that it is unchanged and reproducible from the logs.</li>
</ul>
</div>

<h2 id="limits">Limits of the numbers</h2>
<ul>
<li>It counts events, not judgement. Approving everything never reaches a level, because a rate of zero gives no credential. But the counts alone cannot tell you whether a person read what they approved.</li>
<li>It does not prove that the log is genuine. It proves that the credential is consistent with the logs handed over.</li>
<li>Some fields are heuristics (corrections, external edits, commits, test runs). Each record lists them.</li>
<li>Only Claude Code sessions are counted today.</li>
</ul>

<h2 id="ai-act">About the AI Act</h2>
<p>Art. 14 of Regulation (EU) 2024/1689 requires high-risk AI systems to be designed so that natural persons can effectively oversee them. Art. 26 sets obligations for those who deploy such systems, including assigning oversight to people with the necessary competence, training and authority. Whether and how those articles apply to your situation is a legal question; Steerbook makes no claim about it, and nothing on this site is legal advice.</p>
<p>What Steerbook can be, if someone asks you for it, is one recountable description of what you did in agent sessions, handed over next to your own documentation. Whether it counts for anything is decided by whoever asks, not by Steerbook.</p>
<p>See also: <a href="[[link:verify]]">verify a credential</a> · <a href="[[gh:src/steerbook/regeln/aufsicht-v0.1.yaml]]">the rule set</a> · <a href="[[link:faq]]">FAQ</a></p>
""",
}

P["trailer"] = {
    "title": "Assisted-by commit trailer for AI-assisted code",
    "desc": "Disclose AI help in a commit with an Assisted-by trailer and a changelog paragraph, generated from a Steerbook session record. No session content is included.",
    "kicker": "AI usage disclosure in commits",
    "h1": "Disclose AI-assisted code with an Assisted-by commit trailer",
    "lead": "Some projects ask contributors to say when an AI tool helped write a change. Steerbook prints the trailer and a short changelog paragraph from a session record, with counts but without any content of the session.",
    "body": """
<h2 id="usage">Usage</h2>
<p><code>steerbook trailer &lt;record.json&gt; [--zusammenfassung]</code> prints the trailer, and with <code>--zusammenfassung</code> an English changelog paragraph in front of it. The output below is the repository's example, generated from one of the three example records:</p>
[[c:trailer]]
<ul>
<li><code>Assisted-by:</code> names the tool, its version and the model.</li>
<li><code>Steerbook-Record:</code> is Steerbook's own, optional trailer with the record id, so a reviewer can look up the counts. Leave it out with <code>--ohne-record</code>.</li>
<li>The tool never writes <code>Signed-off-by</code>. That line stays yours.</li>
<li>The text contains only counts. No prompts, no paths, no file names.</li>
<li><code>git interpret-trailers --parse</code> reads the trailers; the tests check it for three message forms.</li>
</ul>

<h2 id="auto">Add it to every commit automatically</h2>
<p><code>steerbook git-hook-install</code> shows what it would set up; with <code>--apply</code> it writes a <code>prepare-commit-msg</code> hook into the repository. From then on every <code>git commit</code> gets the <code>Assisted-by</code> trailer of the latest session that ran in the same folder, at most 12 hours old. Nothing is added when there is no such session, for merges and squashes, or when the trailer is already there (so <code>--amend</code> does not duplicate it). The hook never blocks a commit, and it never overwrites a hook that is not Steerbook's. <code>steerbook git-hook-remove</code> takes it out again. <code>steerbook trailer --aktuell</code> prints what it would add.</p>
<p>The match is made on the folder: the session must have run in the folder where <code>git commit</code> runs, usually the repository root.</p>

<h2 id="why">Why this form</h2>
<p>The LLVM project's AI tool policy asks for a commit message trailer such as <code>Assisted-by: &lt;name of code assistant&gt;</code> and does not fix the format of the value. The Linux kernel documentation on generated content names no fixed trailer and asks for openness in the changelog: which tools, a summary of the help and how it was tested. Steerbook offers both: the trailer, and a paragraph with the counts. The sources are quoted in <a href="[[gh:docs/TRAILER.md]]">docs/TRAILER.md</a> (read 6 Nov 2026); check your project's current policy, which may differ.</p>

<h2 id="honest">What it does not do</h2>
<ul>
<li>It does not decide whether your project accepts AI-assisted changes.</li>
<li>It does not certify the quality of the change or of your review.</li>
<li>It reads Claude Code sessions only.</li>
</ul>
<p>Next: <a href="[[link:how]]">how Steerbook works</a> · <a href="[[link:oversight]]">what it is not</a></p>
""",
}

P["faq"] = {
    "title": "Steerbook FAQ: AI oversight evidence, privacy, limits",
    "desc": "Short answers about Steerbook: what it counts, what leaves your machine, which tools it reads, what it is not, and how to verify a credential.",
    "kicker": "FAQ",
    "h1": "Steerbook: frequently asked questions",
    "lead": "Straight answers, including the uncomfortable ones.",
    "body": "<div class=\"faq\">[[faq]]</div>",
}

L["faq"] = [
    ("What is Steerbook?",
     "<p>Open-source software that counts what a person did in sessions with an AI agent (prompts, interruptions, rejected tool calls, takeovers) from the agent's own log. It creates signed session records and Open Badges 3.0 credentials that anyone can verify. See <a href=\"[[link:how]]\">how it works</a>.</p>"),
    ("Does Steerbook detect AI-generated code?",
     "<p>No. It does not tell whether something was written by an AI. It documents what you did yourself in sessions with an agent, counted from your own log: a recountable description of your involvement, not proof of how a text or a piece of code came about.</p>"),
    ("How can I prove human oversight of an AI agent?",
     "<p>With a Steerbook credential or a supervision credential that others can verify themselves. Both are counts from your logs and self-issued. <a href=\"[[link:oversight]]\">Here is what that shows and what it does not.</a></p>"),
    ("What does “human in the loop” mean here?",
     "<p>That a person takes part in the decisions. Steerbook does not decide that: it counts the moments in a session where the person's actions appear in the log, namely prompts, interruptions, rejections and takeovers.</p>"),
    ("Is Steerbook a certification or evidence under the EU AI Act?",
     "<p>No. It is not a certification, not a seal and not evidence under Art. 14 or Art. 26 of the EU AI Act. The credentials are self-issued. <a href=\"[[link:oversight]]\">Read what it shows and what it does not.</a></p>"),
    ("What data leaves my machine?",
     "<p>None by itself. Steerbook has no upload and no server. A session record holds only counts, times and hashes, with salted references instead of identifiers; it never holds prompts, model output, paths or file names. What you send to others, you choose.</p>"),
    ("Which AI tools does it support?",
     "<p>Only Claude Code today (JSONL session logs). A Cursor reader is not built, because Cursor's session format is not publicly specified and it records no signal for a rejection. The format and a corpus of [[n_cases]] conformance cases are open so that other tools can add readers.</p>"),
    ("Can someone fake the numbers?",
     "<p>A holder cannot change a signed credential without it showing, and a third party who has the logs can recount every record. But the log is the holder's own file, so Steerbook cannot prove that the log is genuine. Treat a credential as consistent, reproducible and self-attested, not as confirmed.</p>"),
    ("Does it judge how well I supervised the agent?",
     "<p>No. It counts events. The levels of the supervision credential are thresholds on those counts; they are a draft and not calibrated on real data.</p>"),
    ("Do I need an account or a registry?",
     "<p>No. Your key is a <code>did:jwk</code> in a local wallet; there is no network registry, no list of people and no acceptance record.</p>"),
    ("How long is a credential valid, and can it be revoked?",
     "<p>[[valid_days]] days. Revocation is optional: it works only if you publish a W3C Bitstring Status List at an https address of your own.</p>"),
    ("How do I verify a credential I received?",
     "<p>With <code>steerbook pruefen</code> or with the offline verification page that <code>steerbook pruefseite</code> writes. See <a href=\"[[link:verify]]\">verify a credential</a>.</p>"),
    ("How do I disclose AI help in a commit?",
     "<p><code>steerbook trailer</code> prints an <code>Assisted-by</code> trailer and a changelog paragraph. See <a href=\"[[link:trailer]]\">the Assisted-by trailer</a>.</p>"),
    ("What is the licence?",
     "<p>The code is under Apache-2.0. The specification, schema, rule sets and corpus are under CC BY 4.0. The code is on <a href=\"[[ghroot]]\">GitHub</a>.</p>"),
    ("Is there a hosted service?",
     "<p>No. The repository contains a command-line tool and a verification page. This website is documentation.</p>"),
]
