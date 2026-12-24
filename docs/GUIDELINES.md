<p align="center"><img src="../assets/icon-180.png" width="44" height="44" alt="DSH CTF Dabadaba Skills icon"></p>

<h1 align="center">Skill Authoring Guidelines</h1>

<p align="center"><a href="../README.md">DSH CTF Dabadaba Skills</a> · <a href="README.md">Guides</a> · <a href="STATUS.md">Release guide</a> · <a href="VERSIONS.md">Versions</a></p>

All skills in `dsh-ctf-dabadaba-skills` follow the open AAIF `agentskills.io` v1 specification and DeepSeek Harness (`@deepseek-ai/dsh`) fail-closed loader rules.

## 1. Directory Layout (Strictly Flat)

```text
skills/
  <skill-name>/
    SKILL.md           # Required entrypoint (150-line hard cap enforced by scripts/validate-repo.mjs)
    references/        # Optional domain checklists, tables, and command refs
    scripts/           # Optional portable, executable read-only helpers
    assets/            # Optional static templates/diagrams
```

- Never nest skills recursively (e.g., `skills/category/subskill/SKILL.md` is rejected).
- `<skill-name>` must match `^[a-z0-9]+(?:-[a-z0-9]+)*$` (1–64 chars) and equal frontmatter `name`.

## 2. Frontmatter Schema

```yaml
---
name: ctf-example
description: Concise third-person action summary stating what it does and when to trigger.
license: MIT
compatibility: python3 >= 3.10, tool-a, tool-b.
metadata:
  category: misc
  version: "1.8.3"
  upstream: "clean-room"
---
```

- **`description`:** Third-person, action-led, `<=55` words (`<=400` chars, ~100-token startup budget). State *what the skill does* and *when to use it* (plus negative scope if needed to stop over-triggering).
- **DSH Invocation Flags (`user-invocable`, `disable-model-invocation`):** Omit when using defaults (`true` / `false`). When intentionally overriding, emit **top-level strict YAML booleans** (`true`/`false`), never quoted strings or camelCase keys.
- **`metadata.category`:** Must match one of the 23 schema categories in `src/index.ts`.

## 3. Body & Local-LLM Clarity Rules

1. Target **40–150 lines** (the repository validator rejects anything above 150, stricter than the AAIF 500-line ceiling). Move long reference tables and command lists into `references/*.md`.
2. Use numbered sequential steps, short decision tables, capability probes (`command -v`), and explicit handoff boundaries so quantized or smaller local models follow the right tool path without thrashing.
3. Modern tooling only: Python 3 (`pycryptodome`, `sympy`, `gmpy2`, `z3`), Volatility 3 (`vol -f`), `ffuf`/`feroxbuster`, `tshark`, Foundry (`cast`/`forge`), `sigrok-cli`.
4. Maintain strict defensive/analytical hygiene: zero functional exploit generators, web shells, C2/evasion code, private CTF flags, tokens, or hardcoded user paths.

## 4. Helper Script Standards

- Executable (`chmod +x`) with portable shebang (`#!/usr/bin/env python3` or `#!/usr/bin/env bash`).
- Zero hardcoded `/home/`, `/Users/`, or `/root/` paths.
- Prefer Python 3 standard library; document any external dependency in `SKILL.md` `compatibility`.
- Must pass `python3 -m py_compile` and `node scripts/validate-repo.mjs`.

## 5. Skill Registry (`index.json`)

- `index.json` at the repository root is **generated, never hand-edited**. Regenerate it with `node scripts/generate-index.mjs` after any skill or frontmatter change.
- `node scripts/generate-index.mjs --check` fails when the committed file differs from a fresh generation, and `scripts/validate-repo.mjs` runs the same comparison, so a stale registry blocks the release.

## 6. Progressive Disclosure Budget

- Every file under `skills/<name>/references/` and `skills/<name>/scripts/` must be linked from that skill's `SKILL.md`; an unlinked file is unreachable and fails validation.
- Every skill, new or untouched, keeps `SKILL.md` at `<=150` lines, each `references/*.md` at `<=150` lines, and at most 2 helper scripts; `scripts/validate-repo.mjs` enforces those limits with no exemption.

## 7. Versioning & Release Hygiene

- Public surfaces (`package.json`, `README.md`, `skills/*/SKILL.md`, Git tags) use standard **SemVer** (`1.8.3` / `v1.8.3`).
- Root `CHANGELOG.md` follows the single-current-release seven-section format, with earlier releases archived under `docs/history/`.
- Update `atelier.yaml` and `version.txt`, and run `pnpm run check` before opening a release PR.
