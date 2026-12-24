<p align="center"><img src="../assets/icon-180.png" width="44" height="44" alt="DSH CTF Dabadaba Skills icon"></p>

<h1 align="center">Architecture</h1>

<p align="center"><a href="../README.md">DSH CTF Dabadaba Skills</a> · <a href="README.md">Guides</a> · <a href="STATUS.md">Release guide</a> · <a href="VERSIONS.md">Versions</a></p>

## System Overview

`dsh-ctf-dabadaba-skills` is a dual-mode package that operates simultaneously as:

1. **A DeepSeek Harness (DSH) Cordis bundle plugin** (`src/index.ts` → compiled `lib/index.js`, wired via `package.json` `dsh.bundle.patch: "./cordis.patch.yml"`).
2. **A standalone AAIF `agentskills.io` flat skill catalog** (`skills/<skill-name>/SKILL.md`, directly copyable into `.dsh/skills/` or `.agents/skills/`).

### Runtime Lifecycle

- **Module-relative resolution:** `resolveBundledSkillsRoot()` computes the skills root from `fileURLToPath(new URL('../skills', import.meta.url))`—never `process.cwd()`—so loading works from any workspace directory or pnpm store layout.
- **Layered precedence:** The plugin registers a lazy `SkillProvider` on `ctx.skills` at `BUNDLED_SKILL_RANK` (`600`). Project-level `.dsh/skills/` (`100`) and `.agents/skills/` (`200`), custom dirs (`300`), and user `~/.dsh/skills/` (`400`) cleanly override bundled skills without modifying the plugin.
- **Progressive disclosure:** `provider.list()` reads frontmatter metadata only (Tier 1 startup catalog); `provider.get()` reads full markdown bodies lazily on activation (Tier 2); `resourceBase` exposes each skill's directory so `references/*.md` and `scripts/*.py` load strictly on demand (Tier 3).
- **Bilingual manifests:** `locale/en.json` and `locale/zh.json` ship as package files (`package.json` `exports` and `files`) and carry the DSH Market labels; the loader itself reads only `skills/`.
- **Scoped teardown:** Registration runs inside `ctx.effect()`, yielding the exact `ctx.skills.registerProvider()` disposer so disabling or uninstalling the plugin removes all provider entries and clears warning caches with zero leaks.

### Skill Registry

- **Generated, never hand-edited:** `index.json` at the repository root lists every skill's category, description, entrypoint, `references/` and `scripts/` payload, and keywords for all 23 skills, including the `jail` category.
- **Generator and determinism check:** `node scripts/generate-index.mjs` walks `skills/` in sorted order and writes fixed-order JSON with a pinned `generated_at` constant (`2026-12-07T00:00:00Z` in the generator, not a release date); `--check` regenerates in memory and exits non-zero when the committed file differs, which is the same comparison the validator runs. The file is build-time metadata: the plugin never reads `index.json` at runtime.
- **Fail-closed frontmatter:** `src/index.ts` rejects camelCase invocation keys, accepts only kebab-case `disable-model-invocation` / `user-invocable` with strict boolean values, and requires `metadata.category` before a skill is registered.

## Trust & Data Boundaries

- **Read-only discovery boundary:** Plugin code performs strictly read-only filesystem reads inside `skillsRoot` (non-recursive 1-level scan of `<skillsRoot>/<dir>/SKILL.md`). It never executes shell commands, spawns daemons, or mutates host files.
- **Untrusted challenge data:** All skills instruct agents to treat CTF handouts, binaries, archives, model checkpoints, and HTTP responses as untrusted data, avoiding unsafe deserialization (`pickle.load`), blind execution of untrusted scripts, or out-of-scope network traffic.
- **Bundled helper scripts:** The 16 Python 3 scripts in `skills/*/scripts/` are standard-library-only and make zero network calls: ten are read-only local file/string analyzers with bounded iteration depth, `der_ec.py`, `pwn_scaffold.py` and `pickle_forge.py` write an artefact only to an explicit `--out` path, `flag_ledger.py` appends candidate digests to a ledger file, and `patch_check.py` replays operator-supplied probe commands while `writeup_check.py` executes manifest steps and can write a redacted report.
- **Dependency isolation:** The plugin imports strictly from scoped `@deepseek-ai/*` packages (`@deepseek-ai/cordis`, `@deepseek-ai/dsh-skill`, `@deepseek-ai/schemastery`), `yaml`, and Node built-ins.
