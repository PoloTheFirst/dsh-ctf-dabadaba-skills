## v1.1.0 (2026-12-06)

# Add DSH Market storefront packaging, raster icon, and bilingual locales

`dsh-ctf-skills` now ships storefront-ready metadata, a 180x180 PNG tile icon, bilingual English and Chinese DSH display locales, and a prebuilt release tarball for one-click DSH Market installation.

### Added

- Added custom 180x180 PNG storefront icon (`assets/icon-180.png`) rendered from `assets/icon.svg` and declared `"icon": "assets/icon-180.png"` in `package.json`.
- Added bilingual DSH display manifests (`locale/en.json`, `locale/zh.json`) exported via `./locale/*.json` and included in packaged artifacts.
- Attached prebuilt `dsh-ctf-skills-1.1.0.tgz` tarball to GitHub Release `v1.1.0` for zero-build DSH Market and archive-URL installation.
- Added `version.txt` and archived prior `v1.0.0` release notes under `docs/history/v1.0.0.md`.
- Extended `scripts/validate-repo.mjs` to validate PNG icon bounds (`<= 256 KiB`), bilingual locale schemas, and the canonical single-current-release changelog contract.

### Changed

- Updated `README.md`, `docs/USER_GUIDE.md`, `docs/AUDIT_REPORT.md`, `docs/assets/skill-map.svg`, `SECURITY.md`, and all 12 `skills/*/SKILL.md` manifests to `1.1.0` with DSH Market and tarball install instructions.
- Updated `atelier.yaml` internal `version-code` pattern to match `1.1.0`.

### Fixed

- Aligned root `CHANGELOG.md` and GitHub Release notes verbatim with the single-current-release seven-section format.

### Removed

- None.

### Tests

- Passed `pnpm run typecheck` (`tsc --noEmit`), `pnpm run build` (`tsc`), and `node scripts/validate-repo.mjs` (`15 passed, 0 failed`), verifying AAIF schema compliance, compiled Cordis plugin mount/filter/teardown, SVG XML, PNG icon dimensions, locale JSON, and secret/path hygiene.
- Passed `python3 -m py_compile` and `--help` checks across all 4 bundled Python 3 analytical helper scripts.

### Verified

- Verified prebuilt `dsh-ctf-skills-1.1.0.tgz` via `pnpm pack` (60 KiB, containing `lib/`, `skills/`, `assets/icon-180.png`, `locale/*.json`, `cordis.patch.yml`, `LICENSE`, and `THIRD_PARTY_NOTICES.md`).
- Verified `atelier-daemon scan-secrets --all` exits `0` with zero findings, and `atelierctl blueprint audit` passes `bcm-changelog-contract`.
- Verified live `@deepseek-ai/dsh` `0.2.2-rc.5` compatibility (`evaluatePluginCompatibility` returned `null`) and GitHub Actions CI workflow completion on `main`.

### Known limitations

- `awesome-dsh-plugin` enforces a 1-day repository age floor (`MIN_AGE_DAYS = 1`) on newly created GitHub repositories; its scheduled `regate.yml` workflow automatically re-checks open PRs every 6 hours once the 24-hour window elapses.

**Version code/name: 1010000 / 1.1.0.**
