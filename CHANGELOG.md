## v1.8.2 (2026-12-13)

# Native lint profiles, a fail-closed CI gate and release-integrity restoration

The plugin now ships the canonical Atelier lint profiles for its JavaScript, TypeScript, Python, JSON, CSS and Markdown sources, a combined CI gate that executes formatting, lint and tests without ignoring failures, and a single-release changelog with the required introduction. Governance and full lint findings return to zero for the 23-skill bundle.

### Added

- Canonical `eslint.config.mjs` flat profile and `pyproject.toml` Ruff/mypy profile at the repository root, with the locked linter-dependency floors recorded in `package.json` and `pnpm-lock.yaml`.
- `lint`, `test`, Ruff check, Ruff format-check and mypy steps in the combined GitHub Actions gate, which now runs formatting, lint and tests without `continue-on-error` or ignored failures.
- `docs/prompts/v1.8.2/` archive with the pinned owner prompt for this release.

### Changed

- Release identity `1.8.2` / `1080200` across `package.json`, `version.txt`, `atelier.yaml`, all 23 skill frontmatter blocks, `index.json`, `README.md`, the user guide, guidelines, tool catalog, audit report and the documentation registries.
- The root changelog now carries only the active release; the shipped v1.8.1 record is preserved byte-for-byte as `docs/history/v1.8.1.md`.
- Python helpers were reformatted with Ruff and aligned with the strict typing contract; JavaScript, TypeScript, Markdown, JSON and CSS sources lint clean under the canonical native profile.
- `docs/FILE_INDEX.md`, the documentation catalog, the inventory and the version register were regenerated for the new release.

### Fixed

- `ATELIER-POL-004`: restored the canonical native profiles and the zero-warning `eslint` command, and installed the locked linter dependencies.
- `ATELIER-CI-001`: the workflow now executes executable formatting, lint and test steps.
- `ATELIER-REL-001` and `ATELIER-REL-002`: the active changelog has the required introduction and exact footer, and the annotated release tag points at the release commit.
- Percent-format style, exception hygiene, typing and Markdown label/heading findings across the bundled helpers and documents were fixed without weakening any test.

### Removed

- The unused `buildIndex` import in `scripts/validate-repo.mjs`.

### Tests

- `pnpm run test` (repository validation suite) — passing; observed counts recorded in section 16 of `docs/AUDIT_REPORT.md`.
- `pnpm run lint` — zero errors under the canonical ESLint profile; `ruff check` and `mypy` — zero findings across 16 helpers; `ruff format --check` and `taplo format --check` — clean.
- `atelierctl lint --all` — zero errors; `atelierctl governance audit --repo .` — zero failed checks; `atelier-daemon scan-secrets --all` — clean.

### Verified

- Local verification ran the pinned commands from the repository root on the release commit; the GitHub Actions workflow re-runs the same formatting, lint, type and validation gates on Ubuntu.
- `git status` is clean apart from intentionally untracked local prompt archives; the six protected workstation drafts are outside this repository and unaffected.
- No personal home paths, credential literals or private hosts are present in the changed files; the validator host-path scan reported zero findings.

### Known limitations

- The GitHub Actions runner is authoritative for the exact Ubuntu toolchain; local runs used the same commands and pinned dependency floors.
- `ruff` and `mypy` cover the bundled standard-library helpers; CTF challenge artifacts are not executed by this release's gates.

**Version code/name: 1080200 / 1.8.2.**
