# Changelog

All notable changes to `dsh-ctf-skills` follow [Semantic Versioning](https://semver.org/).

## [1.1.0] - 2026-12-06

### Added
- Added DSH Market storefront packaging: 180×180 PNG raster icon (`assets/icon-180.png` + vector source `assets/icon.svg`), `"icon"` manifest metadata, and bilingual DSH display locales (`locale/en.json`, `locale/zh.json`) exported via `./locale/*.json`.
- Attached prebuilt release tarball (`dsh-ctf-skills-1.1.0.tgz`) to GitHub Release `v1.1.0` for one-click DSH Market and zero-build archive URL installation.
- Extended `scripts/validate-repo.mjs` to validate raster PNG icon bounds (`<=256 KiB`) and bilingual DSH locale manifests.

### Changed
- Updated `README.md`, `docs/USER_GUIDE.md`, and skill metadata to `1.1.0` with DSH Market and release tarball installation instructions.

## [1.0.0] - 2026-12-06

### Added
- Packaged `dsh-ctf-skills` as a ready-to-install DeepSeek Harness (`@deepseek-ai/dsh`) Cordis ES module plugin with `dsh.bundle.patch` (`cordis.patch.yml`), category toggles, per-skill disable lists, custom overrides, and `ctx.effect()` cleanup.
- Curated 12 flat AAIF `agentskills.io`-compliant CTF skills (`skills/<skill-name>/SKILL.md`) with progressive `references/` guides:
  - `ctf-ai-ml`, `ctf-blockchain`, `ctf-crypto`, `ctf-forensics`, `ctf-hardware`, `ctf-malware`, `ctf-misc`, `ctf-osint`, `ctf-pwn`, `ctf-reverse`, `ctf-triage`, and `ctf-web`.
- Added 4 zero-dependency Python 3 analytical helper scripts (`crypto_triage.py`, `artifact_triage.py`, `binary_triage.py`, `decode_chain.py`).
- Added self-contained SVG architecture, skill taxonomy, and installation flow diagrams under `docs/assets/`.
- Added complete documentation (`README.md`, `docs/USER_GUIDE.md`, `docs/ARCHITECTURE.md`, `docs/GUIDELINES.md`, `docs/AUDIT_REPORT.md`, `CONTRIBUTING.md`, `SECURITY.md`, `THIRD_PARTY_NOTICES.md`) and automated verification via `scripts/validate-repo.mjs` and GitHub Actions CI.

### Changed
- Modernized legacy CTF workflows to Volatility 3 (`vol -f`), `ffuf`/`feroxbuster`, Python 3 (`pycryptodome`, `sympy`, `gmpy2`, `z3-solver`), Foundry (`cast`/`forge`), and `sigrok-cli`.
- Resolved broken upstream invocation flags (`disable-model-invocation: true`, string `user-invocable`), broken relative links (`ctf-malware`), and 500-line body overflows (`ctf-misc`).
