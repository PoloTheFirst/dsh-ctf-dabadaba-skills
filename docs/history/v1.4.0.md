## v1.4.0 (2026-12-09)

# Step 0 handout gate, tool-less host fallbacks, and a 143-card experience corpus

### Added

- `skills/ctf-triage/references/handout-reachability-gate.md`: Step 0 gate that decides whether a handout can produce the flag before any tool call - inventory, question attachment, payout reachability, input-driven payout census, service payout shapes, media review, host capability, payout determinacy, unknown-primitive branch, opaque-container check.
- `skills/ctf-triage/references/tool-less-host-fallbacks.md`: stdlib-only fallbacks for a host without tshark, objdump, OCR or vendor tools, including firmware (Intel HEX) and decoded-image recipes.
- Blind-solve protocol v4 in the training harness: spoiler stripping at staging, dummy-flag canary rotation, forward-reproduction guard, quarantine ledger, and zero flag exposure to depth-2 solvers.
- Card corpus of 143 validated ExperienceCards distilled from the blind baseline, both training waves, 53 mined transcripts and the curated seeds.
- Validator rows for anti-flag-leak scanning, per-skill disclosure budget and training-artifact exclusion (21 to 24 checks).

### Changed

- Every `SKILL.md` now opens with a one-line pointer to the Step 0 gate.
- Crypto: N-way fixed-IV keystream recovery with a coverage gate; Wiener before lattice when `e` and `n` share a bit length.
- Reverse: stack-immediate payload tables; mount-less runner for harness sandboxes; producer-first rule for data blobs.
- Forensics: small-text carve and render; custom containers without specifications.
- Network: known-plaintext key schedule for custom protocols.
- Pwn: computed-jump route row and a win-path filename check.

### Fixed

- Staging no longer erases a valid sealed manifest when a later stage attempt fails; staging is atomic and validates before swapping.
- Staging no longer drops payload directories named `dist`, `assets`, `src`, `env` or `public`.
- Forward-reproduction guard treats an empty candidate as a failure and exports `CHALLENGE_DIR` so solvers reproduce outside the container.
- Locale and documentation counts follow the generated index instead of hard-coded numbers.

### Removed

- Hard-coded skill counts from the validator; counts are derived from the tree.

### Tests

- 24 validator checks, including a synthetic flag shape that must fire, a 151-line budget sample that must be rejected, and three tracked-artifact samples that must be excluded.
- Blind baseline of 58 handouts, a 6-run regression wave (6/6 solved), and two training waves over 18 handouts: 5 solved, 10 `insufficient_handout`, 2 failed, 1 `invalid_handout`, zero answer leaks.

### Verified

- `npm run check` - 24 passed, 0 failed.
- `node scripts/generate-index.mjs --check` - index up to date.
- `atelierctl governance audit --repo .` - pass, 0 failed.
- Regression wave solved all 6 previously solved handouts with the new rules, so the gate costs no capability.
- Forward reproduction via `harness/verify.py --candidate-file` and `harness/blind_guard.py` for every solved training run: 5 of 5 MATCH against the sealed manifest hashes.

### Known limitations

- The gate adds decisions, not solvers: handouts whose payout is remote or under-determined still end as `insufficient_handout`.
- Offline text extraction from rendered images depends on OCR or a vision reader; the stdlib recipe stops at a legible bit-plane, not at transcription.
- Card counts and friction statistics come from a single training distribution (CSAW years 2013-2023 plus a curated benchmark slice).

**Version code/name: 1040000 / 1.4.0.**
