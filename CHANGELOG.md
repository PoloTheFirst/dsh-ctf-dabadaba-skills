## v1.8.3 (2026-12-17)

# DeepSeek Harness 0.3.0-rc.3 compatibility

The plugin now loads on DeepSeek Harness 0.3.0-rc.3: its engines and dsh-skill peer ranges admit the 0.3.0 release-candidate and stable line, the development toolchain tracks the matching dsh-skill, cordis and schemastery releases, and the compatibility matrix and documentation state the extended range.

### Added

- `>=0.3.0-rc.0 <0.4.0-0` arm on `engines.dsh` and the `@deepseek-ai/dsh-skill` peer, so DSH `0.3.0-rc.3` and the 0.3.x line are admitted while `0.3.0-alpha.1` stays rejected.
- `docs/prompts/v1.8.3/` archive with the pinned owner request for this release.
- `docs/AUDIT_REPORT.md` section 17 recording the compatibility evidence and the smoke test.

### Changed

- Development dependencies moved to `@deepseek-ai/dsh-skill` `0.3.0-rc.3` and `@deepseek-ai/cordis` `4.2.1`; the runtime dependency on `@deepseek-ai/schemastery` moved to `~3.20.1`, matching the DSH 0.3.0-rc.3 runtime.
- `scripts/validate-repo.mjs` compatibility matrix now accepts DSH `0.3.0-rc.3` and `0.3.0` and cordis `4.2.1`, keeps rejecting `0.3.0-alpha.1`, and reports the extended range.
- `docs/USER_GUIDE.md` and the `docs/AUDIT_REPORT.md` target platform state the extended range and the verified `0.3.0-rc.3` runtime; the README DSH badge reads `0.2.2+ | 0.3.x`.
- Release identity `1.8.3` / `1080300` across `package.json`, `version.txt`, `atelier.yaml`, all 23 skill frontmatter blocks, `index.json`, `README.md`, the user guide, guidelines, tool catalog, audit report and the documentation registries; the `v1.8.2` changelog is archived verbatim as `docs/history/v1.8.2.md`.

### Fixed

- DSH 0.3.0-rc.3 skipped the plugin at boot with `Plugin dsh-ctf-dabadaba-skills@1.8.2 is incompatible with dsh 0.3.0-rc.3` because `<0.3.0-0` excludes every 0.3.0 prerelease; the extended range admits the installed runtime.

### Removed

- None.

### Tests

- `pnpm run typecheck`, `pnpm run build`, `pnpm run validate` (25 passed / 0 failed), `pnpm run lint` (zero errors), `pnpm run format:check`, `pnpm run lint:python` (Ruff and mypy clean across 16 helpers).
- `atelierctl lint --repo .` reports 0 errors and `atelierctl governance audit --repo .` passes 10 of 10 checks; `atelier-daemon scan-secrets --all` is clean.
- Semver matrix check: the new range satisfies `0.3.0-rc.3` and `0.3.0` and still rejects `0.3.0-alpha.1`, `0.2.1` and `1.0.0` under both plain and include-prerelease evaluation.

### Verified

- Installed the packed `dsh-ctf-dabadaba-skills-1.8.3.tgz` into a scratch profile on DSH 0.3.0-rc.3 and booted the profile: no `skipping profile bundle` warning, so the plugin is admitted by the runtime requirement check.
- `pnpm pack --dry-run` produces `dsh-ctf-dabadaba-skills-1.8.3.tgz`.

### Known limitations

- DSH 0.3.0-rc.3 was verified by installing the package and booting a profile; no full solving session was run against it.
- Other installed plugins that still declare the old range (for example `@michengai/dsh-code-review@1.0.18`) remain skipped by DSH 0.3.0-rc.3 independently of this plugin.

**Version code/name: 1080300 / 1.8.3.**
