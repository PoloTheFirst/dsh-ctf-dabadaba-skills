<!-- ATELIER-COCKPIT:BEGIN adapter=codex-repo hash=520593908e65fcd9d1706a4b2f724fba32971b9eaa53ae6a4f406807ed39ebb5 -->
- **Governance SSOT:** Follow `~/.local/share/atelier-cockpit/governance/UNIVERSAL_AGENT_RULES.md` (`sha256=520593908e65fcd9d1706a4b2f724fba32971b9eaa53ae6a4f406807ed39ebb5`). Do not duplicate universal rules or create per-model rulebooks.
- **Pre-Flight Alarm:** Halt before editing if a Handoff Contract or `atelierctl governance check-alarm` reports `CRITICAL_ALARM` without `override_confirmed: true`.
- **Prompts & Packaging:** Move loose prompts from the workspace root (`~/Projects/`) or `_archive/` into `docs/prompts/vX.Y.Z/` + `INDEX.md` (`local/` if raw in public repo) and flip `status` on closeout; follow `package-management` for Linux/Windows releases.
- **Budget & Audit:** Keep combined Codex `AGENTS.md` chain `< 32 KiB`; verify `atelierctl governance audit --repo .` (`exit 0`) and `atelier-daemon scan-secrets --all`.
<!-- ATELIER-COCKPIT:END -->

# Repository Agent Instructions (`dsh-ctf-dabadaba-skills`)

Concise operating rules for coding agents modifying this repository.

## Core Invariants

1. **Scoped DSH Imports Only:** Import strictly from `@deepseek-ai/*` (`@deepseek-ai/cordis`, `@deepseek-ai/dsh-skill`, `@deepseek-ai/schemastery`), `yaml`, and `node:*`. Never import bare `cordis` or `schemastery`.
2. **Flat AAIF Layout:** Every skill lives at `skills/<kebab-name>/SKILL.md` (`name` matches directory, `<=150` lines enforced by `scripts/validate-repo.mjs`, concise third-person `description`, optional `references/` and `scripts/`). Emit `user-invocable` / `disable-model-invocation` only as top-level strict booleans when overriding defaults.
3. **Commit Prebuilt `lib/`:** After editing `src/`, run `pnpm run build` and commit `lib/` so `github:` installs work without pnpm `prepare` build blocks.
4. **Public SemVer Isolation:** Keep `package.json`, `README.md`, `skills/*/SKILL.md`, and Git tags strictly pure SemVer (`1.5.1` / `v1.5.1`). Track internal numeric version codes only inside `atelier.yaml` and the canonical `CHANGELOG.md` footer.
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
