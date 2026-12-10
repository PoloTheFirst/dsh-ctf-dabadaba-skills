## v1.5.1 (2026-12-10)

# Documentation Refresh: Release References, Helper Roster & Line Budgets

### Added

- `docs/AUDIT_REPORT.md` sections 8 and 9: a v1.5.0 delta audit (measured-oracle grading, blind-solve corpus, service substrate, skill folds) and this refresh's change record.
- `docs/TOOL_CATALOG.md` bundled-helper index: all 10 `skills/*/scripts/*.py` helpers mapped to their owning skill before the category tables.
- `docs/ARCHITECTURE.md`: bilingual manifest bullet (`locale/en.json`, `locale/zh.json`) and a fail-closed frontmatter bullet (camelCase keys, kebab-case strict booleans and a missing `metadata.category` are rejected).

### Changed

- README badge, both install URLs, the catalog heading and the changelog blurb now point at `v1.5.1`; the entry tarball URL resolves at that tag.
- README and `docs/USER_GUIDE.md` helper roster corrected from 7 to 10 scripts, with `patch_check.py` (replays probe commands) and `writeup_check.py` (executes manifest steps, can write a redacted report) called out as the two non-read-only helpers.
- Line budgets in `docs/GUIDELINES.md`, `AGENTS.md`, `CONTRIBUTING.md` and `docs/AUDIT_REPORT.md` reconciled with the validator: a 150-line cap on every `SKILL.md` and every `references/*.md`, with no exemption for untouched skills.
- `docs/USER_GUIDE.md`: the DSH engine range is the real union `>=0.2.2-rc.1 <0.3.0-0 || >=0.2.3-alpha.0 <0.3.0-0`, and `dsh plugin allow-version` is shown with its required `--dsh-version <exact> --accept-risk` flags.
- `docs/ARCHITECTURE.md`: `index.json` `generated_at` documented as the pinned generator constant `2026-12-07T00:00:00Z`, not a release date, and the file as build-time metadata never read at runtime.
- `locale/en.json` and `locale/zh.json` now advertise 10 standard-library helper scripts.
- `docs/AUDIT_REPORT.md`: release label, DSH range, shipped-catalog label, Git-tag example and archived-history range corrected; sections 5-7 marked as release-date snapshots.

### Fixed

- Stale `v1.4.0` release references in `README.md` (badge, two install commands, catalog heading, changelog blurb) and the `v1.4.0` title in `docs/TOOL_CATALOG.md`.
- Reference-guide count in `README.md` (48+ -> 62) and the description-word limit in `docs/AUDIT_REPORT.md` (`<=45` -> `<=55`).
- `MERGE` target count in `docs/AUDIT_REPORT.md` (6 -> 7 skills).

### Removed

- The 250-line target and 500-line hard-cap wording that no longer matched `scripts/validate-repo.mjs`.

### Tests

- `pnpm run validate` -> `Summary: 25 passed, 0 failed`.
- `pnpm run typecheck && pnpm run build` -> clean, `git diff --exit-code lib/` -> no drift.
- `node scripts/generate-index.mjs --check` -> up to date; `python3 -m py_compile skills/*/scripts/*.py` -> clean.

### Verified

- All 23 `skills/*/SKILL.md` frontmatter versions, `package.json`, `version.txt`, `atelier.yaml` (`^1050100$`) and `index.json` agree on 1.5.1.
- `dsh-ctf-dabadaba-skills-1.5.1.tgz` built with `pnpm pack` and attached to the v1.5.1 GitHub release; install URL in README verified against the uploaded asset name.
- No `skills/*/SKILL.md` body and no `src/` file changed: the release is documentation and version identity only.

### Known limitations

- Documentation-only release: no capability, skill or behavior change; v1.5.0 remains the latest feature release.
- `pnpm pack` ships `lib/`, `locale/`, `index.json`, `package.json`, `skills/` and `assets/` by design, so the corrected `docs/` prose is visible on GitHub and in the repository, not inside the tarball.

**Version code/name: 1050100 / 1.5.1.**
