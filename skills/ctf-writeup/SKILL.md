---
name: ctf-writeup
description: MUST load when writing up or verifying a solved challenge. Produces reproducible writeups and evidence ledgers with SHA-256 artifact hashes, pinned tool versions, second-path verification, flag redaction, and disclosure checklists.
license: MIT
compatibility: POSIX shell with sha256sum, git; optional asciinema, script, jq, pytest.
metadata:
  category: writeup
  version: "1.8.4-dev.1"
  upstream: "CTF Tooling Atlas §20.9 & Appendix E (MIT, authored clean-room)"
---

# CTF Writeups, Evidence Capture & Reproducibility

A strong CTF writeup allows an independent solver to verify every observation and reproduce the solution cleanly—without leaking live competition secrets, private host paths, or unverified assumptions.

## Step 1 — Enforce Pre-Publication Safety & Hygiene Checks

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

Before publishing or exporting any writeup:
1. **Event rules check:** Confirm the competition has ended (or organizers explicitly allow writeups) and never publish exploit code for live, unpatched services.
2. **Redaction scan:** Strip live credentials, API keys, session tokens, internal hostnames, local user paths, and (if rules require) active flags.
3. **Coordinated disclosure:** If you discovered an unintended vulnerability in event infrastructure or a real third-party dependency, report it privately to the organizers/maintainers—do not include it in a public writeup before remediation.

## Step 2 — Standard 10-Section Writeup Structure

Every complete writeup should cover these ten sections (full Markdown template in [references/writeup-and-evidence-template.md](references/writeup-and-evidence-template.md)):

| # | Section | Required Evidence |
| :--- | :--- | :--- |
| 1 | **Challenge metadata** | Event name, challenge title, category, point value, author, flag format, rules |
| 2 | **Artifacts** | Filenames, byte sizes, `SHA-256` hashes, and original source/archive references |
| 3 | **Environment** | OS/container digest, pinned tool versions (`tool --version`), libc/Python version |
| 4 | **Triage** | Initial read-only observations (`file`, `checksec`, `exiftool`, `tshark`) that selected the path |
| 5 | **Hypothesis** | Clear statement of the suspected weakness/mechanism and why alternatives were ruled out |
| 6 | **Solve path** | Numbered, self-contained commands and minimal scripts with verbatim confirming outputs |
| 7 | **Flag** | Exact recovered flag (or redacted placeholder if policy requires) and exact derivation point |
| 8 | **Verification** | Second independent check or clean re-run inside a fresh container/working directory |
| 9 | **Defenses** | Root cause analysis and concrete remediation (patch diff, config fix, or architectural control) |
| 10 | **References** | Primary documentation, RFCs/standards, URLs, page titles, and retrieval dates |

## Step 3 — Verification & Citation Rules

- **Verify before claiming:** Never cite a tool as run or installed unless you captured its actual output in the current session.
- **Prefer primary docs:** Cite official RFCs, language/tool docs, and vendor advisories over transient blog posts; note retrieval dates and archive URLs where helpful.
- **Deterministic scripts:** Save solver scripts with pinned dependencies and regression checks (`pytest`/`bats`) rather than relying on unreproducible manual GUI edits.

## Step 4 — Offline Reproducibility and Redaction Drills

Friction this closes: a writeup that replays only on the solver's machine, and secrets that survive
because redaction was a manual read-through. Both are drilled offline against local fixtures.

```bash
python3 scripts/writeup_check.py verify manifest.json                # cold replay; exit 0 = every digest matches
python3 scripts/writeup_check.py redact draft.md --dry-run           # findings only, non-zero exit while any remain
python3 scripts/writeup_check.py redact draft.md --write draft.redacted.md
```

Drills (cold replay, redact-then-re-verify, and a negative control that corrupts one handout byte
to prove the gate bites) are in
[references/reproducibility-and-redaction.md](references/reproducibility-and-redaction.md).

Not solvable offline: a solve whose only path crossed a live service or a hosted lookup (BLAST,
PubChem, an online decompiler). Record the transcript and its digest instead, and say plainly that
the replay is not reproducible offline.

## Flag Ledger (`scripts/flag_ledger.py`)

The `skill` result prints `Base directory for this skill: <path>`; invoke the helper there in ONE bash call:
`python3 "<base>/scripts/flag_ledger.py" {add,verify,list,report}` — e.g.
`add --challenge web-easy --module web --candidate @candidate.txt`, then
`verify --challenge web-easy --evidence platform-echo.txt`, then `report --strict`.

`add` stores only the candidate's SHA-256 and length, never the literal; `verify` refuses to mark a challenge
solved without an evidence path or `text:<note>`; `report --strict` exits non-zero while any challenge is
unverified, so a guessed flag cannot be reported as solved.

## Scripts

- [scripts/flag_ledger.py](scripts/flag_ledger.py) — append-only flag ledger: `add` records a candidate digest, `verify` marks it solved only against evidence, `list`/`report` render the table.
- [scripts/writeup_check.py](scripts/writeup_check.py) — `verify` re-proves an evidence manifest (artifact digests, tool versions, step digests); `redact` finds flag shapes, tokens, credential URLs, internal hosts and home paths.

## References

- [references/writeup-and-evidence-template.md](references/writeup-and-evidence-template.md) — Copy-ready 10-section Markdown writeup skeleton, evidence capture commands (`script`/`asciinema`/`sha256sum`), redaction checklist, and disclosure guide.
- [references/reproducibility-and-redaction.md](references/reproducibility-and-redaction.md) — Evidence-manifest schema, digest ledger, redaction coverage and blind spots, and the three offline drills (cold replay, redact-then-re-verify, negative control).