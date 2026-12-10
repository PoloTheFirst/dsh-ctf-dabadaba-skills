## v1.8.0 (2026-12-11)

# Six Depth References Distilled from the Redteam Corpus

### Added

- `skills/ctf-web/references/injection-and-server-side.md` — SQL injection (union/blind/time, dialect tells, WAF bypass), SSTI engine table with RCE paths, command and argument injection, SSRF pivots, LFI wrappers, XXE and deserialization.
- `skills/ctf-web/references/auth-client-and-desync.md` — JWT (`alg` confusion, `kid`/`jwk`, weak HMAC), OAuth redirect and PKCE flaws, session/CSRF, XSS sinks with CSP bypasses, prototype pollution, request smuggling and desync, cache poisoning, race conditions.
- `skills/ctf-crypto/references/prng-and-nonce-attacks.md` — LCG and MT19937 state recovery, nonce reuse and biased-nonce lattices, a nine-step RSA ladder from small-`e` to Coppersmith, CBC padding oracles, LFSR and PQC recognition.
- `skills/ctf-pwn/references/heap-and-format-string.md` — glibc heap layout across 2.26–2.34, tcache/fastbin/unsorted primitives, the named house techniques, FSOP, format-string reads and writes, ret2csu/ret2dlresolve, seccomp ORW.
- `skills/ctf-reverse/references/anti-analysis-and-vm.md` — anti-debug and anti-VM checks with bypasses, packer handling, VM dispatch recovery alongside `vm_recover.py`, and Go/Rust/.NET/WASM runtime signatures.
- `skills/ctf-forensics/references/windows-and-network-artifacts.md` — registry/EVTX/MFT/prefetch/Amcache/SRUM parsers, timeline discipline, Volatility plugins, pcap reassembly, TLS decryption and USB HID decoding.

### Changed

- Reference guides 62 → 68 in `README.md`; each new file is linked from its owning `SKILL.md` `## References` list.
- `THIRD_PARTY_NOTICES.md` records [SeaOf0/dsh-redteam-model](https://github.com/SeaOf0/dsh-redteam-model) (MIT) as the topic-coverage source, with all text rewritten and shortened for the 150-line budget.
- Release identity `1.8.0` / `1080000` across `package.json`, `version.txt`, `atelier.yaml`, all 23 skill frontmatter blocks, `README.md`, `docs/USER_GUIDE.md`, `docs/TOOL_CATALOG.md`, `docs/GUIDELINES.md`, `docs/AUDIT_REPORT.md` and `index.json`.
- The `v1.7.0` changelog is archived verbatim as `docs/history/v1.7.0.md`.

### Fixed

- None: this release adds reference depth and does not change plugin behaviour.

### Removed

- None.

### Tests

- `pnpm run check` 25 passed / 0 failed, including the reference budget (68 references, every file ≤150 lines) and every `SKILL.md` link resolving on disk.
- `node scripts/generate-index.mjs --check` up to date; `py_compile` over 16 helper scripts; `atelierctl governance audit --repo .` 9 passed / 0 failed; `atelier-daemon scan-secrets --all` clean.

### Verified

- New reference lengths: 89, 68, 68, 66, 61 and 66 lines — all under the 150-line cap the validator enforces.
- `pnpm pack --dry-run` produces `dsh-ctf-dabadaba-skills-1.8.0.tgz` and the seven-command exit-0 gate passes.

### Known limitations

- The upstream corpus is 125 files and 60,946 lines; only 12 of its files are ≤150 lines, so this release is a distillation, not an import. Further topics remain on the backlog (exotic algebra, ZKP, kernel depth, CAD forensics, CTFd automation).
- No measured effect: these are reference documents, and no paired evaluation was run for this release (the account budget was reserved, not spent).
- Distillation risks omission: a technique absent here is not evidence that it is unusable, only that it did not survive the 150-line cut.

**Version code/name: 1080000 / 1.8.0.**
