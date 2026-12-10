## v1.6.1 (2026-12-11)

# Plugin Details Document Fix

### Added

- None: this patch changes declarations and documentation only.

### Changed

- `locale/en.json` and `locale/zh.json` declare `meta.detail` as `README.md`, the Markdown path DSH renders as a plugin's long description, instead of a prose sentence.
- `README.md`, `docs/USER_GUIDE.md`, `docs/TOOL_CATALOG.md`, `docs/GUIDELINES.md`, `docs/AUDIT_REPORT.md`, `index.json` and all 23 `skills/*/SKILL.md` frontmatter blocks carry the `1.6.1` release identity.

### Fixed

- The DSH plugin page reported "The plugin declares an invalid details file." and never showed the long description: `meta.detail` must be a relative Markdown path inside the package, and the prose value raised `DetailFailure` with reason `invalid` on every page load.
- The published `1.6.0` tarball carries the same prose value, so `v1.6.0` installs show the same error; this patch replaces it.

### Removed

- The stale "10 standard-library Python 3 helper scripts" claim in both locale files; fifteen helpers ship and the README already documents them.

### Tests

- `pnpm run check` passes 25 checks with 0 failures, covering the `1.6.1` -> `1060100` version math, `version.txt`, `atelier.yaml`, the changelog contract and the frontmatter of all 23 skills.
- `python3 -m py_compile` over the 15 helper scripts, `node scripts/generate-index.mjs --check` and `atelierctl governance audit --repo .` (9 passed, 0 failed).

### Verified

- Reproduced the defect before the fix: `readPackageDocument()` raised `DetailFailure` with reason `invalid` and the message `locale/en.json: meta.detail must name a Markdown file`.
- After the fix the same call returns `{ origin: 'readme', path: 'README.md' }`, so the plugin page renders the document instead of the error line.
- `pnpm pack --dry-run` produces `dsh-ctf-dabadaba-skills-1.6.1.tgz` and `atelier-daemon scan-secrets --all` reports no findings.

### Known limitations

- `v1.6.0` stays published with the defect until an install moves to `1.6.1`; the marketplace entry has to point at the new tarball for that to happen.
- Helper adoption is still unmeasured as behaviour: `helper_call_rate` remains 0.000 across the paired evaluations (d40), so the helpers ship as documented capability rather than demonstrated practice.

**Version code/name: 1060100 / 1.6.1.**
