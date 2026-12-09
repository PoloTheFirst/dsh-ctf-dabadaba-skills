---
name: ctf-writeup
description: Produces reproducible, auditable CTF writeups and evidence ledgers with SHA-256 artifact hashes, pinned tool versions, second-path verification, flag redaction, primary-source citations, and coordinated vulnerability disclosure checklists. Use when documenting, verifying, or publishing CTF solutions.
license: MIT
compatibility: POSIX shell with sha256sum, git; optional asciinema, script, jq, pytest.
metadata:
  category: writeup
  version: "1.4.0"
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

## References

- [references/writeup-and-evidence-template.md](references/writeup-and-evidence-template.md) — Copy-ready 10-section Markdown writeup skeleton, evidence capture commands (`script`/`asciinema`/`sha256sum`), redaction checklist, and disclosure guide.
