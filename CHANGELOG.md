## v1.5.0 (2026-12-10)

# Cloud blind-solve training, measured-oracle grading, and skill folds from friction

### Added

- Experience corpus grown to 762 staged handouts (304 with a staged challenge tree) and 59 graded verdict rows: 33 solved, 26 ungradable or no-solve, each row carrying `candidate_sha256` and the sealed canary digest it was checked against.
- Cloud blind-solve wave on `deepseek-account/deepseek-flash` at `reasoning_effort: max`: 12 solver runs plus a service-mode fleet, every solve graded by the per-run rotatable canary and every container torn down after grading.
- Rootless service substrate (`harness/svc_cloud.py` + `harness/sandbox.py --service`): a per-run container on `127.0.0.1:<port>`, a fresh prefix- and length-preserving canary sealed outside the run directory, `CONNECTION_INFO.txt` as the only handed-over address, and a listener-authoritative health probe that republishes the port when the entrypoint binds elsewhere.
- A/B harness for skill packs (`ab/arms/arm-{noskill,v140,v150}.yml`, `ab/run_ab.py`, `ab/grade_ab.py`) and a 92-row routing query set with its own validator.
- `skills/ctf-reverse/references/dynamic-and-unpacking.md`: UPX stubs whose section tables are destroyed (detect from the stub, parse with pyelftools, three unpack paths when `upx` is absent).
- `skills/ctf-triage/references/handout-reachability-gate.md`: a baked fallback literal on the `fopen`-failure branch is the payout when it is well-formed, never `insufficient_handout`.

### Changed

- `skills/ctf-reverse/references/static-and-ghidra.md`: the stack-immediate transform is read from the compare site (`not`/`neg`/`add`, not only a sibling XOR key).
- Grading is by measured oracle class: canary digest first, sealed `flag_sha256` second, checker verdict for validator handouts, and forward reproduction for dynamic-flag items - a literal match alone no longer decides a verdict.
- Verdict writing merges by slug instead of replacing the file, and a placeholder-shaped candidate can never grade as a solve.

### Fixed

- Container health no longer reports up for a rootless port that is bound but has no listener; the runner reads the container's own `LISTEN` set and republishes the real port.
- Service containers pass `net.ipv4.ip_unprivileged_port_start=0` per container, so a non-root entrypoint can bind port 80 without editing the host's container configuration.
- Staging hashes the flag literal before scrubbing and strips write-up, solution and exploit files by name at any depth, so a recipe can no longer ship inside a handout.

### Removed

- The `/tmp/abhome` A/B home: it has no credential stack, so the account provider fails with `ACCOUNT_SIGN_IN_REQUIRED` and the arms could not run; the `abh` profile in the real DSH home replaces it.
- The fixed per-category row target for the training sweep: the corpus is a continuous stream that ends on the owner's budget stop, not on a row count.
### Tests

- 25 validator checks, 0 failed, including the payload-budget, vocabulary, anti-leak, tracked-artifact and deterministic-index rows.
- Routing validator: 92 rows, 23 skills x 4, unique ids, real skill directories, split rule applied, no prompt naming a skill.

### Verified

- `node scripts/validate-repo.mjs` - 25 passed, 0 failed (after the two skill folds of this release).
- Service fleet: 15 containers brought up across two waves, every solve graded by its own sealed canary, zero canary bytes inside a solver workspace.
- A/B isolation proven by a skill-listing probe: the no-skill arm sees zero `ctf-*` skills, both skill arms see all 23.

### Known limitations

- The A/B sample is 3 validation rows per arm and is reported as inconclusive: all three arms produced byte-identical candidates on two of the three items, so no accuracy delta can be claimed.
- Several validation rows admitted as `checker_verdict` are exploit targets rather than validators, so a correct candidate can grade `checker_rejected`; those rows are reclassified in the defect ledger, not counted as solves.
- Sealed-final coverage is one arm only: the released pack solved 6 of the 7 sealed final items (one on literal evidence with `lookup_risk`, one `no_solve` after two attempts), so the final set measures the release but carries no cross-arm comparison.

**Version code/name: 1050000 / 1.5.0.**