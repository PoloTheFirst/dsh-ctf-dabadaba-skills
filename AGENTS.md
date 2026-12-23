<!-- ATELIER-COCKPIT:BEGIN adapter=codex-repo hash=0848bfb482bbc29fcaaf0f4648f6031fcb484973baa67a2b2abba56188c01c26 -->
1. Before editing, run `atelierctl governance check-alarm`. Halt on `CRITICAL_ALARM` unless `override_confirmed: true`.
2. Run `atelierctl lint --repo .` and `atelierctl governance audit --repo .`. Resolve every failing rule and verify both exit 0.
3. Run project tests, record verified status with `atelierctl project sync` and obtain explicit approval before publishing or syncing external repositories.
4. For schema v2 releases, run `atelierctl fleet verify --repo . --json`. Resolve failing or missing release evidence, including README, changelog and docs_synced_version. Keep unverified forward targets open until GitHub Latest, commit, notes and downloads agree.
5. Atelier Universe apps use Material 3 Expressive and a dedicated symbolic Atelier icon per repository. Ehekatl keeps its own lore-based artwork. Respect archival, upstream and system configuration boundaries.
6. Record source review, target tests and delivery separately for each component, edition and platform. A design declaration or build file proves only metadata. For release acceptance require current target results, accessible light and dark UI evidence where applicable, tested error recovery, versioned boundaries, health, redaction and rollback. Use `atelierctl fleet verify --repo . --level tested --json` with the updated verifier and verify actual delivery separately. Keep missing, blocked, failed or stale results open.
7. When the owner completes a stable version or moves to a patch, inspect `atelierctl release list` before advancing. If no decision exists, pin the current commit and notes with `atelierctl release review --project ID --tag TAG --event complete` or `--event next-patch` on the updated daemon. Preserve existing decisions. Review original notes and download hashes before selecting a channel. Never publish without explicit authorization for that target. After approval verify the actual GitHub Latest pointer, peeled tag, title, notes and downloads. Never demote a newer stable.
<!-- ATELIER-COCKPIT:END -->

# Repository Agent Instructions (`dsh-ctf-dabadaba-skills`)

Concise operating rules for coding agents modifying this repository.

## Core Invariants

1. **Scoped DSH Imports Only:** Import strictly from `@deepseek-ai/*` (`@deepseek-ai/cordis`, `@deepseek-ai/dsh-skill`, `@deepseek-ai/schemastery`), `yaml`, and `node:*`. Never import bare `cordis` or `schemastery`.
2. **Flat AAIF Layout:** Every skill lives at `skills/<kebab-name>/SKILL.md` (`name` matches directory, `<=150` lines enforced by `scripts/validate-repo.mjs`, concise third-person `description`, optional `references/` and `scripts/`). Emit `user-invocable` / `disable-model-invocation` only as top-level strict booleans when overriding defaults.
3. **Commit Prebuilt `lib/`:** After editing `src/`, run `pnpm run build` and commit `lib/` so `github:` installs work without pnpm `prepare` build blocks.
4. **Public SemVer Isolation:** Keep `package.json`, `README.md`, `skills/*/SKILL.md`, and Git tags strictly pure SemVer (`1.6.0` / `v1.6.0`). Track internal numeric version codes only inside `atelier.yaml` and the canonical `CHANGELOG.md` footer.
5. **Security & License Hygiene:** Keep all contributions MIT-compatible, analytical/defensive, and free of hardcoded host paths, tokens, or private flags.

## Build & Verify

```bash
pnpm install --frozen-lockfile
pnpm run typecheck
pnpm run build
pnpm run validate
python3 -m py_compile skills/*/scripts/*.py
```

## Atelier Cockpit project status

At releases, milestones, blockers, or handoffs, update the workstation status from this repo root:

```bash
atelierctl project sync --repo "$PWD" --status "Short verified factual status and next action"
```

If `atelierctl` is unavailable, record one short factual line in `docs/ATELIER_STATUS.md`.
