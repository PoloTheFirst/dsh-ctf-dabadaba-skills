# Repository Agent Instructions (`dsh-ctf-dabadaba-skills`)

Concise operating rules for coding agents modifying this repository.

## Core Invariants

1. **Scoped DSH Imports Only:** Import strictly from `@deepseek-ai/*` (`@deepseek-ai/cordis`, `@deepseek-ai/dsh-skill`, `@deepseek-ai/schemastery`), `yaml`, and `node:*`. Never import bare `cordis` or `schemastery`.
2. **Flat AAIF Layout:** Every skill lives at `skills/<kebab-name>/SKILL.md` (`name` matches directory, `<250` lines target, `<500` hard cap, concise third-person `description`, optional `references/` and `scripts/`). Emit `user-invocable` / `disable-model-invocation` only as top-level strict booleans when overriding defaults.
3. **Commit Prebuilt `lib/`:** After editing `src/`, run `pnpm run build` and commit `lib/` so `github:` installs work without pnpm `prepare` build blocks.
4. **Public SemVer Isolation:** Keep `package.json`, `README.md`, `skills/*/SKILL.md`, and Git tags strictly pure SemVer (`1.2.0` / `v1.2.0`). Track internal numeric version codes only inside `atelier.yaml` and the canonical `CHANGELOG.md` footer.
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
