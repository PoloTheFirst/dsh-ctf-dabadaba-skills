# Prompt & Plan Index (`dsh-ctf-dabadaba-skills`)

> Registry of every planner brief, override, plan and audit dossier in this repository. Private prompt bodies live in
> `docs/prompts/local/`, which is gitignored on this public repository because they carry workstation paths and
> training-run directories; the two raw owner prompts keep byte-exact SHA-256 pins in
> [`verbatim.txt`](verbatim.txt) and are exempt from frontmatter injection. The later public audit excerpt is also pinned verbatim. Other archived planner records carry the canonical
> YAML frontmatter (`project`, `version`, `internal_code`, `kind`, `status`, `date`, `agent`).

| # | File | Version | Code | Kind | Status | Date | Summary |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `v1.8.1/01-governance-follow-up.md` | 1.8.1 | 1080100 | Governance follow-up | archived | 2026-12-13 | [Post-release audit](v1.8.1/INDEX.md) · verbatim owner excerpt · [Owner request excerpt](01-governance-follow-up.md) |
| 2 | `v1.8.2/01-governance-cleanup-release.md` | 1.8.2 | 1080200 | Governance cleanup | archived | 2026-12-13 | [Native lint profiles, CI gate and release integrity](v1.8.2/INDEX.md) · verbatim owner prompt · [Owner prompt](01-governance-cleanup-release.md) |
| 3 | `v1.8.3/01-dsh-0.3.0-rc3-compatibility.md` | 1.8.3 | 1080300 | Compatibility | archived | 2026-12-17 | [DSH 0.3.0-rc.3 compatibility](v1.8.3/INDEX.md) · owner request excerpt · [Owner request](01-dsh-0.3.0-rc3-compatibility.md) |

<details>
<summary>Local records kept outside Git</summary>

- Local record | `local/deepseek-v4.1-max.md` | Raw owner planner prompt for the v1.3.0 build (frozen verbatim, SHA-256 pinned)
- Local record | `local/dsh_ctf_dabadaba_skills_carbon_prompt.md` | Raw owner audit-and-release prompt for the public v1.3.0 launch (frozen verbatim, SHA-256 pinned)
- Local record | `local/CTF_TOOLING_CATALOG.md` | `1.2.0` · `1020000` · `creation` · `completed` · 2026-12-07 · Master tool atlas: 400+ tools routed by challenge artefact and category
- Local record | `local/PLAN_v1.3.0.md` | `1.3.0` · `1030000` · `upgrade` · `completed` · 2026-12-07 · DSH CTF Dabadaba Skills - v1.3.0 Planning Dossier
- Local record | `local/PLAN_v1.3.1.md` | `1.3.1` · `1030100` · `fix` · `completed` · 2026-12-09 · Plan v1.3.1 — DSH 0.2.3-alpha.2 compatibility, host pnpm remediation, version parity
- Local record | `local/PLAN_v1.4.0.md` | `1.4.0` · `1040000` · `upgrade` · `completed` · 2026-12-09 · PLAN v1.4.0 (1040000) — Full-Spectrum Discovery, Heavy Subagent Training, Skill Distillation
- Local record | `local/PLAN_v1.5.0.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-09 · v1.5.0 anti-overfitting pure-offline plan: canary/sealed-digest/checker grading, service substrate, A/B harness, folds
- Local record | `local/01-v1.3.1-compat-planner-prompt.md` | `1.3.1` · `1030100` · `fix` · `completed` · 2026-12-09 · STRICT PLANNER-ONLY PROMPT — dsh-ctf-dabadaba-skills v1.3.1 (1030100) DSH Compatibility & Governance Fix
- Local record | `local/01-v1.4.0-training-planner-prompt.md` | `1.4.0` · `1040000` · `upgrade` · `completed` · 2026-12-09 · STRICT PLANNER-ONLY PROMPT — dsh-ctf-dabadaba-skills v1.4.0 (1040000) Full-Spectrum CTFtime/GitHub Discovery, Heavy Subagent Training & Skill Distilla
- Local record | `local/01-v1.5.0-planner-prompt.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-09 · STRICT PLANNER-ONLY PROMPT — dsh-ctf-dabadaba-skills v1.5.0 (1050000) Off-Peak Heavy Training, Containerized Blind Solving, Local & Extra-Source Reinf
- Local record | `local/02-v1.5.0-append-directives.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-09 · v1.5.0 (1050000) Append Directives — Corpus Scope Decision, Pre-Wave Fixes, 23/23 Gap Fill & Anti-Bloat Guardrails
- Local record | `local/03-v1.5.0-append-overrides.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-09 · v1.5.0 (1050000) Authoritative Override Addendum #3 — Precedence Lock, Gradability Gate, Podman Network Isolation & Billing Saturation Stop
- Local record | `local/04-v1.5.0-append-consolidation.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-09 · v1.5.0 (1050000) Final Consolidation Override #4 (04 > 03 > 02 > 01)
- Local record | `local/05-v1.5.0-buildability-fix.md` | `1.5.0` · `1050000` · `fix` · `completed` · 2026-12-09 · v1.5.0 Buildability & False-insufficient_handout Rescue Override (#5)
- Local record | `local/06-v1.5.0-concurrency-scaling.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-09 · v1.5.0 (1050000) High-Concurrency Subagent Saturation Directive (#6)
- Local record | `local/07-v1.5.0-offline-core4-pivot.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-09 · v1.5.0 (1050000) Authoritative Pivot — Pure Offline Core-4 Blind Training (rev, pwn, forensics, crypto)
- Local record | `local/08-v1.5.0-offline-expanded-override.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-09 · v1.5.0 (1050000) Authoritative Spec (#8-Rev2) — Anti-Overfitting Pure-Offline Skill Evolution
- Local record | `local/09-v1.5.0-deepseek-max-training-override.md` | `1.5.0` · `1050000` · `fix` · `completed` · 2026-12-10 · v1.5.0 (1050000) Override #9 — Switch All Blind Training Solvers to deepseek-v4.1-flash (max) & Restore Cloud Fleet Concurrency
- Local record | `local/10-v1.5.0-retry-failed-solves.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-10 · v1.5.0 (1050000) Override #10 — Retry & Finish Previously Failed Solves on deepseek-v4.1-flash (max)
- Local record | `local/11-v1.5.0-continuous-pool-saturation.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-10 · v1.5.0 (1050000) Override #11 — Eliminate Batch Tail-Drain & Enforce Continuous Concurrent Pool Saturation
- Local record | `local/12-v1.5.0-14plus2-slot-allocation.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-10 · v1.5.0 (1050000) Override #12 — Exact 14 + 2 = 16 Subagent Slot Allocation (Flat Direct Dispatch)
- Local record | `local/13-v1.5.0-25usd-cap-and-hardening.md` | `1.5.0` · `1050000` · `upgrade` · `completed` · 2026-12-10 · v1.5.0 (1050000) Override #13 — Hard $25.00 USD Full-Lifecycle Budget Lock & Remaining 6-Flaw Hardening
- Local record | `local/PLAN_v1.6.0.md` | `1.6.0` · `1060000` · `upgrade` · `completed` · 2026-12-10 · Plan v1.6.0 - activation root cause, five bundled helpers, paired evaluation and release settlement
- Local record | `local/01-v1.6.0-planner-prompt.md` | `1.6.0` · `1060000` · `upgrade` · `completed` · 2026-12-10 · STRICT PLANNER-ONLY PROMPT - v1.6.0 (1060000) skill activation, bundled helper shipping and off-peak evaluation
- Local record | `local/02-v1.6.0-sync-v150-plugin-first.md` | `1.6.0` · `1060000` · `fix` · `completed` · 2026-12-10 · v1.6.0 sync of the v1.5.0 activation work with plugin-first ordering
- Local record | `local/03-v1.6.0-true-64-concurrency-fix.md` | `1.6.0` · `1060000` · `fix` · `completed` · 2026-12-10 · v1.6.0 true 64-slot cloud concurrency fix
- Local record | `local/04-v1.6.0-peak-hour-qwen-bridge.md` | `1.6.0` · `1060000` · `upgrade` · `completed` · 2026-12-10 · v1.6.0 peak-hour bridge routing
- Local record | `local/05-v1.6.0-halogen-local-peak-bridge.md` | `1.6.0` · `1060000` · `fix` · `completed` · 2026-12-10 · v1.6.0 halogen-local peak-hour bridge
- Local record | `local/06-v1.6.0-fix-stalled-halogen-pool.md` | `1.6.0` · `1060000` · `fix` · `completed` · 2026-12-10 · v1.6.0 stalled halogen pool: stale process tree, process-group timeouts
- Local record | `local/07-v1.6.0-settlement-prompt.md` | `1.6.0` · `1060000` · `upgrade` · `completed` · 2026-12-10 · v1.6.0 settlement - activation root-cause fix, Gate-0 smoke test and final h2h4

</details>

## Archive state

- `local/` — 30 files (22 prompts and overrides, 5 plans, 1 tool atlas, 2 raw owner prompts), all `status: completed` after the
  v1.6.0 settlement.
- `_superseded/`, `_unassigned/`, `_trash/` — empty. Superseded drafts and orphan prompts were re-homed to
  `atelier-cockpit/docs/prompts/` during the v1.3.0 and v1.4.0 intakes, with SHA-256 verification recorded in
  `docs/history/`.

## Verify a private archive

A clean clone contains the public records and SHA-256 pins. The two original owner prompts stay on the
trusted workstation. For a local governance audit, set `TRUSTED_CHECKOUT` to the root of the original
checkout and run these commands from the new checkout.

```sh
python3 -B tools/docs/private_pins.py --source "$TRUSTED_CHECKOUT"
python3 -B tools/docs/private_pins.py
atelierctl lint --repo .
atelierctl governance audit --repo .
```

The first command checks the committed pins and restores only missing, ignored files. The second is
read-only. If a file is missing or differs, recover the matching original before retrying. Never stage
the private archive, replace a digest or count an ignored prompt as a public release record.

## v1.8.4-dev.1

| # | File | Version | Code | Kind | Status | Date | Summary |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | `v1.8.4-dev.1/01-development-checkpoint.md` | 1.8.4-dev.1 | 1080301 | fix | completed | 2026-12-23 | Development version intake |
