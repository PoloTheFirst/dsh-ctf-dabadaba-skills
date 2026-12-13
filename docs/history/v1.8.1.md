## v1.8.1 (2026-12-11)

# Documentation Accuracy: Helper Roster and Skill Highlights

### Added

- `docs/AUDIT_REPORT.md` section 15 records this accuracy pass, the two documentation defects it closes, and the packaged-artefact check that proves the corrections ship inside the tarball.

### Changed

- `README.md` headline corrected from fifteen to **sixteen** bundled helper scripts, matching `skills/*/scripts/`.
- `README.md` skill rows for `ctf-web` and `ctf-writeup` now describe what those skills actually ship: injection/auth/desync classes and the verified-only `flag_ledger.py`.
- `docs/USER_GUIDE.md` prerequisite section rewritten from ten helpers to the sixteen that ship, with the classification corrected (ten read-only analyzers, three `--out` writers, `flag_ledger.py`, and the two executors).
- Release identity `1.8.1` / `1080100` across `package.json`, `version.txt`, `atelier.yaml`, all 23 skill frontmatter blocks, `README.md`, `docs/USER_GUIDE.md`, `docs/TOOL_CATALOG.md`, `docs/GUIDELINES.md`, `docs/AUDIT_REPORT.md` and `index.json`.
- The `v1.8.0` changelog is archived verbatim as `docs/history/v1.8.0.md`.

### Fixed

- `docs/prompts/INDEX.md` advertised `tools/prompts_index.py --check` as its validation step, but that tool enumerates git-tracked files and `docs/prompts/local/` is gitignored by this repository's own rule, so the check could never pass. The index now states the real rule: the registry is checked against the working tree and the release contract is enforced by `scripts/validate-repo.mjs`.
- The packaged tarball carried the pre-correction README and user guide; with this release the documents inside `dsh-ctf-dabadaba-skills-1.8.1.tgz` match the repository.

### Removed

- None.

### Tests

- `pnpm run check` 25 passed / 0 failed, including the 150-line reference budget (68 references), the 23-skill frontmatter version check against `1.8.1`, and the changelog contract.
- `node scripts/generate-index.mjs --check` up to date; `py_compile` over 16 helpers; `atelierctl governance audit --repo .` 9 passed / 0 failed; `atelier-daemon scan-secrets --all` clean.

### Verified

- Packed artefact inspected directly: `package/README.md` inside the tarball states sixteen helper scripts and sixty-eight reference guides. The user guide is repository documentation and is not part of the package payload (the `files` list ships `README.md`, `LICENSE` and `THIRD_PARTY_NOTICES.md` from the root).
- `pnpm pack --dry-run` produces `dsh-ctf-dabadaba-skills-1.8.1.tgz`; the seven-command exit-0 gate passes on the release commit.

### Known limitations

- Documentation-only release: no skill, helper or plugin behaviour changed.
- Historical audit sections 5-14 keep the counts that were true on their release dates; they are dated snapshots, not current claims.

**Version code/name: 1080100 / 1.8.1.**
