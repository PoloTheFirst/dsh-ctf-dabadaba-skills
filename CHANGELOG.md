## v1.7.0 (2026-12-11)

# Flag Ledger, Stuck Threshold & Endgame Discipline

### Added

- `skills/ctf-writeup/scripts/flag_ledger.py`: an append-only flag ledger with `add`, `verify`, `list` and `report`. `add` stores only the candidate's SHA-256 and length, `verify` marks a challenge solved only against an evidence path or `text:<note>`, and `report --strict` exits non-zero while anything is unverified.
- `skills/ctf-triage/SKILL.md` `## Step 4 — Time Budget, Stuck Threshold & Endgame`: one deliberate escalation at 30 minutes without a new verified fact, park at 45 with blockers written down, submit only verified flags, and spend the last 15–20 % of the clock reconciling unsubmitted flags instead of opening new hard challenges.
- `skills/ctf-writeup/SKILL.md` flag-ledger section plus its `## Scripts` roster entry, so the ledger is one bash call from the printed base directory.
- `docs/AUDIT_REPORT.md` section 13 recording this release, its verification and its limits.

### Changed

- Helper roster 15 → 16 in `README.md`, `docs/ARCHITECTURE.md` and `docs/TOOL_CATALOG.md`, with `flag_ledger.py` classified as a ledger writer rather than a read-only analyzer.
- Release identity `1.7.0` / `1070000` across `package.json`, `version.txt`, `atelier.yaml`, all 23 `skills/*/SKILL.md` frontmatter blocks, `README.md`, `docs/USER_GUIDE.md`, `docs/TOOL_CATALOG.md`, `docs/GUIDELINES.md`, `docs/AUDIT_REPORT.md` and `index.json`.
- `CHANGELOG.md` follows the single-current-release contract; the `v1.6.1` entry is archived verbatim as `docs/history/v1.6.1.md`.

### Fixed

- A guessed, remembered or duplicated flag can no longer be reported as solved through this repository's tooling: `verify` refuses to run without evidence, and `report --strict` keeps an unverified challenge visible as a non-zero exit.

### Removed

- None.

### Tests

- Ledger smoke test: `add` → `verify` rejected a `text:echo`-free claim, accepted a file path and a `text:` note, and `report --strict` returned zero once every challenge was verified.
- `pnpm run check` 25 passed / 0 failed, including `--help` and compilation for all 16 helpers; `node scripts/generate-index.mjs --check` up to date; `atelierctl governance audit --repo .` 9 passed / 0 failed; `atelier-daemon scan-secrets --all` clean.

### Verified

- Seven-command exit-0 gate passed and `pnpm pack --dry-run` produces `dsh-ctf-dabadaba-skills-1.7.0.tgz`.
- `flag_ledger.py --help` documents all four subcommands; the ledger file is created at `out/flag-ledger.jsonl` unless `--ledger` overrides it.

### Known limitations

- The stuck-threshold and endgame guidance is prose: its effect is only observable across a multi-hour event and no live-event measurement accompanies this release.
- `helper_call_rate` is 0.000 in every graded run to date (d40), so ledger adoption by the model is unproven; the helper is exercised by the repository's own smoke test only.
- The ledger is only as strong as the evidence handed to `verify`: `text:<note>` accepts an operator claim by design, and the tool hashes the candidate rather than proving it came from the live target.

**Version code/name: 1070000 / 1.7.0.**
