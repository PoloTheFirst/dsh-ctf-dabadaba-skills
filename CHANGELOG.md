## v1.6.0 (2026-12-10)

# Skill Activation, Bundled Answer Shapes & Live-Oracle Safeguards

### Added

- `src/index.ts` activation section: `ACTIVATION_ORDER = 900` and `ACTIVATION_TEXT` are registered as a `${providerName}/activation` system-prompt section through a guarded `ctx.effect`, with `inject = ['skills', 'systemPrompt']` so the catalogue stays first in the inject array.
- Five standard-library helpers, each reachable in one bash call through the skill's returned `resourceBase.path`: `skills/ctf-crypto/scripts/der_ec.py` (`build`, `parse`, `order`, `verify`), `skills/ctf-reverse/scripts/vm_recover.py` (`table`, `run`, `search`), `skills/ctf-pwn/scripts/pwn_scaffold.py` (`offset`, `pack`, `leaks`, `chain`), `skills/ctf-misc/scripts/pickle_forge.py` (`build`, `disasm`, `allowlist`), `skills/ctf-jail/scripts/payload_shape.py` (`check`, `powers`, `pad`).
- A `**Start here.**` block as the first body text of each of the five helper skills: it names the subcommands and one worked example instead of a discovery round.
- `docs/prompts/local/training-v1.6.0/`: evaluation harness and checkpoints (procedural pool, paired runner, sealed-service staging) used to measure this release.

### Changed

- All 23 `skills/*/SKILL.md` descriptions now open with an action trigger (`MUST load before bash on <artifacts>; bundles scripts/<helper>.py ...`) inside the `scripts/validate-repo.mjs` budget (`descWords <= 55`, `desc.length <= 400`).
- `skills/ctf-triage/SKILL.md` states the live-oracle rule: a remembered or public flag literal is never submitted, because a rotated canary only accepts bytes the target minted itself.
- `skills/ctf-pwn/SKILL.md` carries explicit exploit-pacing guidance; the five helper skills carry a `## Checkpoint discipline` section that asks for the helper first and for verified primitives persisted to `out/`.
- Release identity moved to `1.6.0` / `1060000`: `package.json`, `version.txt`, `atelier.yaml`, all 23 skill frontmatters, `README.md`, `docs/USER_GUIDE.md`, `docs/TOOL_CATALOG.md`, `docs/GUIDELINES.md`, `docs/AUDIT_REPORT.md`, and a regenerated `index.json`. The README helper count moved from ten to fifteen.
- `CHANGELOG.md` follows the single-current-release contract; the `v1.5.1` entry is archived verbatim as `docs/history/v1.5.1.md`.

### Fixed

- Helper invocation could never resolve: the old `python3 scripts/<helper>.py --help` ran in the challenge working directory, not the skill root. The skill text now invokes `python3 "<resourceBase.path>/scripts/<helper>.py" <subcommand>` directly.
- `run_final.py` stamped elapsed time when handles were collected rather than when a process exited, which produced synthetic 600 s rows; a polling `watch()` now records each real finish time and kills only the handle that reaches its absolute deadline.
- `stage_final.py` gained `--restage` / `--reason` / `--finalize` so a re-seal refreshes canary and metadata without dropping `category` or `restage_reason`; `stage_round.py` routes seal rows to the correct per-service file.
- Paired evaluation reused a cold `DSH_HOME` per run, so the ~30 KB system prompt never hit the provider prefix cache; one persistent home per arm keeps repeat runs at roughly $0.044-0.089 each.
- `skills/ctf-pwn/scripts/pwn_scaffold.py` no longer carries a literal 62-character alphabet, which the governance public-leak scan read as a high-entropy secret (`ALPHABET` is now built from `string.ascii_*`).

### Removed

- The `--help`-first discovery round in the five helper skills, superseded by the direct base-directory invocation.
- The unused `reap()` helper in `harness/run_final.py`, superseded by `watch()`.

### Tests

- `tests/test_helpers_core.py` 7/7 and `tests/test_helpers_aux.py` 9/9 pass as plain scripts; every helper runs with `python3 -B` and imports only the standard library.
- `pnpm run check` 25 passed / 0 failed; `node scripts/generate-index.mjs --check` reports the index up to date; `python3 -m py_compile` covers all 15 shipped scripts; `pnpm pack --dry-run` produces `dsh-ctf-dabadaba-skills-1.6.0.tgz`.
- `atelierctl governance audit --repo .` passes 9/9 including the public-leak scan; `atelier-daemon scan-secrets --all` is clean.

### Verified

- Paired evaluation, 36 graded runs over six sealed services at a 360 s cap: the candidate arm loaded a skill in 83.3 % of runs against 0.0 % for `1.5.1`, and canary-verified solves were 6/18 against 8/18.
- The anti-recall rule holds: no candidate run submitted a memorised public flag for `fi-uiuctf-positive-thinking`, which had produced such a submission before the rule.
- The seven-command exit-0 gate passed with zero failures, `podman ps` is empty, and `halogen-flash` remains `Exited (137)` with its image untouched.

### Known limitations

- Helper adoption did not move: `helper_call_rate` stayed 0.000 in every graded run, so the helpers ship as documented capability that the model has not yet chosen over an inline solver.
- The solve comparison rests on four discordant runs (exact McNemar p = 0.625). This release claims an activation change with measured skill-loading behaviour, not a capability gain.
- The evaluation harness under `docs/prompts/local/training-v1.6.0/` is repository material and is not part of the packed tarball.

**Version code/name: 1060000 / 1.6.0.**
