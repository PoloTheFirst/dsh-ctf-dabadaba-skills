<!-- ATELIER-COCKPIT:BEGIN adapter=codex-repo hash=4bcf7d487fca091096db0626210745c11acecfc08dbf0d20c5d85e42dadfb797 -->
1. Before editing, run `atelierctl governance check-alarm`. Halt on `CRITICAL_ALARM` unless `override_confirmed: true`.
2. Run `atelierctl lint --repo .` and `atelierctl governance audit --repo .`. Resolve every failing rule and verify both exit 0.
3. Run project tests, record verified status with `atelierctl project sync` and obtain explicit approval before publishing or syncing external repositories.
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
