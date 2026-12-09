## v1.3.1 (2026-12-09)

# Support DSH 0.2.3-alpha.2 ranges, add the governance block, and close docs parity

### Added

- `governance:` block in `atelier.yaml`: adapters `codex`, `antigravity`, `dsh`; `public_repo: true` (enables the public leak scan); `sync_managed_blocks: true`; null model defaults; empty `private_leak_patterns`.
- Validator row for compatibility ranges: every declared range is tested under both plain and `includePrerelease` SemVer semantics, so a range that only passes in one mode fails the gate.
- `semver` devDependency for that row, and `docs/history/v1.3.0.md` as the archived previous release notes.

### Changed

- `engines.dsh` and peer `@deepseek-ai/dsh-skill` widened to `>=0.2.2-rc.1 <0.3.0-0 || >=0.2.3-alpha.0 <0.3.0-0`; peer `@deepseek-ai/cordis` to `^4.1.0 || ^4.2.0-alpha.1`; dev pins to cordis `~4.2.0-alpha.1`, dsh-skill `0.2.3-alpha.2`.
- `cordis.patch.yml` now mounts all 23 categories, and `skills/ctf-triage/SKILL.md` names 23 specialist skills.
- Version identity moves to `1.3.1` / internal `1030100` across package.json, version.txt, atelier.yaml, AGENTS.md, all 23 SKILL.md metadata blocks, README, docs, and `docs/assets/skill-map.svg`.
- `.agent/rules/atelier-standards.md` Workspace Delta placeholders now carry this repository's id, verify commands, and write scope.

### Fixed

- DSH `0.2.3-alpha.2` was outside the declared ranges for plain SemVer consumers (the host only matched because `dsh-app-boot` passes `includePrerelease`). The widened union admits `0.2.2-rc.5`, `0.2.3-alpha.2`, `0.2.3`, and `0.2.9`, and still refuses `0.3.0-alpha.1`, `0.3.0`, and `1.0.0` thanks to the `-0` upper bounds.
- Host-level Track A defect: the global pnpm shim was a shebang-less placeholder, so DSH's shell-less spawn failed with `ENOEXEC`; `node ~/.local/lib/node_modules/pnpm/install.js` relinked the native `12.25.1` binary.

### Removed

- The temporary `PLAN_v1.3.0-raw.md` filename; the file is now `PLAN_v1.3.0.md` with its SHA-256 unchanged.

### Tests

- Compatibility matrix for `engines.dsh`, `@deepseek-ai/dsh-skill`, and `@deepseek-ai/cordis`, each accepted/rejected set run with and without `includePrerelease`.
- Full gate re-run against the host `dsh 0.2.3-alpha.2` / `cordis 4.2.0-alpha.3` install: typecheck, build, repository validator, registry determinism, and Python compile.
- `pnpm pack` canary: 23 `SKILL.md` entries, `lib/index.js`, `lib/index.d.ts`, `index.json`, and `cordis.patch.yml` present, no `docs/prompts/local`.

### Verified

- `pnpm run check` -> 21 passed, 0 failed.
- `node scripts/generate-index.mjs --check` -> `index.json is up to date`.
- `atelierctl governance audit --repo .` -> exit 0 in public-repo mode with 0 findings.
- `atelier-daemon scan-secrets --all` -> exit 0.

### Known limitations

- Track A is host-local: the fix touches `~/.local/lib/node_modules/pnpm`, not this repository, so the tarball carries nothing for it.
- `@deepseek-ai/schemastery` stays at `~3.19.0` in `dependencies`; the host may load a second copy, and the plugin only relies on the `Config['~standard']` schema interface.

**Version code/name: 1030100 / 1.3.1.**
