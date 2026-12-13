# DSH v1.8.2 governance cleanup and release prompt

Resolve all 6 remaining static governance findings in `$HOME/Projects/dsh-ctf-dabadaba-skills` and ship patch release `v1.8.2` (`1080200`) so `atelierctl governance audit --repo .` and `atelierctl lint --all` both return 0 findings.

### Read First (Authoritative Contracts — Do Not Guess)
- `$HOME/Projects/atelier-cockpit/docs/maintainers/CHANGELOG_GUIDELINES.md`
- `$HOME/.local/state/atelier-cockpit/receipts/fleet-evidence-112/resolution/fleet-02/dsh/findings.json`
- `$HOME/.local/state/atelier-cockpit/receipts/fleet-evidence-112/resolution/dsh-182-review/changelog-control.json`
- Reference a passing polyglot repo (`$HOME/Projects/ehekatl-first-blood` or `$HOME/Projects/ctf-archive-bot`) for exact `eslint.config.mjs`, `package.json`, `pyproject.toml`, and `.github/workflows/*.yml` structure.

### Exact Steps
1. **Restore Canonical Native Lint Profiles (`ATELIER-POL-004` x3):**
   - Create canonical `eslint.config.mjs` and `pyproject.toml` at repo root matching `atelier-cockpit`'s `ATELIER-POL-004` contract.
   - Update `package.json` (and lockfile if required) with the canonical linter dependency floors and zero-warning `lint` script.
2. **Restore Combined CI Gate (`ATELIER-CI-001` x1):**
   - Update `.github/workflows/` so CI runs executable formatting, lint (`npm run lint`, `ruff format --check`, `ruff check`, `mypy` as declared), and tests with zero `continue-on-error: true` or ignored failures.
3. **Run Full Verification Locally:**
   - Run all newly configured linters and the complete test suite (all 12 administrative tests + all operational tests). Apply ONLY minimal, behavior-preserving formatting/typing fixes if any linter flags existing files—zero test weakening, zero unreasoned suppressions, zero personal home paths.
4. **Cut Compliant Single-Release `v1.8.2` (`1080200`) (`ATELIER-REL-001` + `ATELIER-REL-002`):**
   - Follow `CHANGELOG_GUIDELINES.md` strictly: keep **only** the single active `v1.8.2` (`2026-12-13`) release in root `CHANGELOG.md` (with introductory paragraph, all 7 ordered sections, and exact version footer). Do NOT retain `v1.8.1` in root `CHANGELOG.md`—`v1.8.1` stays preserved untouched on its existing Git tag and GitHub Release.
   - Bump `version.txt` and all synchronized version/internal-code declarations to `1.8.2` (`1080200`).
5. **Commit, Tag, Publish & Sync Fleet to 15/15:**
   - Stage with explicit file paths only (never `git add -A` or `git add .`), commit on `main`, and create annotated tag `v1.8.2` at `HEAD` with `GIT_COMMITTER_DATE="$(git show -s --format=%cI HEAD)" git tag -a v1.8.2 -m "v1.8.2"`.
   - Confirm `atelierctl governance audit --repo .` and `atelierctl lint --all` return **0 findings** across all rules.
   - Push `main` and `refs/tags/v1.8.2`, create the GitHub Release (`gh release create v1.8.2 --title "v1.8.2" --notes-file CHANGELOG.md --latest=true`), and verify remote GitHub Actions CI passes green.
   - Re-sync `atelier-cockpit` project statuses (`15/15` passing), update `$HOME/.local/state/atelier-cockpit/receipts/fleet-evidence-112/FINAL-CLOSEOUT.md`, and verify the 6 protected untracked WIP drafts in `atelier-cockpit` remain byte-for-byte unchanged. Do not modify `atelier-cockpit` code or touch Halogen.
