# Contributing to `dsh-ctf-dabadaba-skills`

Contributions that refine analytical workflows, modernize CTF tooling, add safe read-only helper scripts, or improve DSH plugin ergonomics are welcome.

## Development Setup

```bash
git clone https://github.com/PoloTheFirst/dsh-ctf-dabadaba-skills.git
cd dsh-ctf-dabadaba-skills
pnpm install --frozen-lockfile
```

## Making Changes

1. Read [docs/GUIDELINES.md](docs/GUIDELINES.md) before adding or editing any `SKILL.md`.
2. Keep skills concise (`<=150` lines, enforced by `scripts/validate-repo.mjs`) and put detailed lookup tables under `skills/<name>/references/`.
3. If you edit `src/index.ts`, rebuild `lib/` (`pnpm run build`) and commit the updated `lib/` files so `github:` installs stay build-free.
4. Keep public docs strictly standard SemVer and verify all relative Markdown links.

## Required Verification Gate

Run all checks locally before opening a pull request:

```bash
pnpm run typecheck
pnpm run build
pnpm run validate
python3 -m py_compile skills/*/scripts/*.py
```

All pull requests are validated automatically by `.github/workflows/validate.yml`.
