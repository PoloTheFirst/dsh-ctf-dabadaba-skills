<p align="center"><img src="../assets/icon-180.png" width="44" height="44" alt="DSH CTF Dabadaba Skills icon"></p>

<h1 align="center">Audit Report &amp; Curation Matrix (<code>dsh-ctf-dabadaba-skills</code>)</h1>

<p align="center"><a href="../README.md">DSH CTF Dabadaba Skills</a> · <a href="README.md">Guides</a> · <a href="STATUS.md">Release guide</a> · <a href="VERSIONS.md">Versions</a></p>

**Release:** `1.8.3`  
**Audit Date:** 2026-12-10  
**Target Platform:** DeepSeek Harness (`@deepseek-ai/dsh` `>=0.2.2-rc.1 <0.3.0-0 || >=0.2.3-alpha.0 <0.3.0-0 || >=0.3.0-rc.0 <0.4.0-0`, verified on `0.2.2-rc.5`, `0.2.3-alpha.2`, `0.2.3`, `0.2.9` and `0.3.0-rc.3`), AAIF `agentskills.io` v1  
**License Posture:** Pure `MIT` (zero GPL/AGPL contamination; zero vendored copyleft engines)

---

## 1. Local Raw Inventory Summary (Read-Only Raw CTF Skills Archive)

The read-only archive contained **26 `SKILL.md` directories** from two distinct MIT-licensed upstream collections:

1. **Top-level 9 skills (`ljagiello/ctf-skills`, MIT):** `ctf-ai-ml`, `ctf-crypto`, `ctf-forensics`, `ctf-malware`, `ctf-misc`, `ctf-osint`, `ctf-pwn`, `ctf-reverse`, `ctf-web`.
2. **Nested repository (`Cristallin2006/DSH-CTF-Mode`, MIT, 17 skills):** `analysis-memory`, `analysis-orchestration`, `analysis-session`, `android-re`, `ctf-attack-chain`, `ctf-crypto`, `ctf-misc`, `ctf-mode`, `ctf-web`, `ghidra-core`, `ghidra-static`, `pwn-exploit`, `re-dynamic`, `re-triage`, `re-unpack`, `traffic-analysis`, `vuln-audit`.

### Key Defects Identified in Raw Inputs

| Defect Class | Affected Sources | Verified Findings | Remediation |
| :--- | :--- | :--- | :--- |
| **Broken DSH Invocation Flags** | `ctf-ai-ml`, `ctf-malware`, `ctf-osint`, `ctf-web` (all 9 top-level) | `disable-model-invocation: true` disables auto-routing on 4 core categories; `metadata.user-invocable: "false"` uses string values nested under `metadata` instead of top-level booleans. | Remove broken overrides; rely on DSH boolean defaults (`modelInvocable: true`, `userInvocable: true`) and only emit top-level boolean flags when intentionally overriding. |
| **Hardcoded Non-DSH Tooling** | All 9 top-level skills | `allowed-tools: Bash Read Write Edit Glob Grep Task WebFetch WebSearch` and Claude-Code-specific `compatibility` strings. | Replace with portable CLI tool requirements in `compatibility` and omit Claude-only `allowed-tools`. |
| **Line & Token Budget Overruns** | `ctf-misc` (515 lines), `ctf-forensics` (381 lines), `ctf-crypto` (334 lines); 70–90-word descriptions | Exceeds AAIF 500-line hard limit (`ctf-misc`) and ~100-token startup catalog budget; degrades local-LLM skill selection. | Rewrite all `SKILL.md` bodies under `<220` lines with concise third-person descriptions (`<=55` words) and move tables/details to `references/`. |
| **Flat Sibling `.md` Dump & Broken Links** | All 9 top-level skills; `ctf-malware` (5 broken links) | 13–23 `.md` files dumped at skill root instead of `references/`; `ctf-malware/SKILL.md` links to nonexistent `scripts-and-obfuscation.md`. | Consolidate into AAIF `references/` subdirectories; verify 0 broken relative links via `scripts/validate-repo.mjs`. |
| **Technical Rot & Host Coupling** | `ctf-forensics`, `ctf-reverse`, `ctf-pwn`, `ctf-misc`, `DSH-CTF-Mode/ghidra-core`, `analysis-session` | Legacy Volatility 2 (`vol.py` / `volatility -f`), Python 2 syntax, ambiguous `pycrypto` vs. `pycryptodome`, hardcoded user/home paths, and 105-file vendored `ghidra-rpc` daemon. | Modernize to Volatility 3 (`vol -f`), `ffuf`/`feroxbuster`, Python 3 (`pycryptodome`, `z3`, `pwntools`), `tshark`, `ghidra` headless CLI, and zero hardcoded paths. |
| **Language & Runtime Coupling** | All 17 `DSH-CTF-Mode` skills | Chinese-only prose coupled to proprietary host hooks (`plugins/analysis-orchestration`, `runtime/analysis-v1`), plus 3 duplicate slugs (`ctf-crypto`, `ctf-misc`, `ctf-web`). | Extract high-signal analytical methodology into clean English skills; drop host-coupled orchestration plugins. |
| **Prompt/Security Hygiene** | `ctf-ai-ml`, `ctf-web`, `DSH-CTF-Mode/ctf-web` | Raw prompt-injection phrases inside markdown bodies and offensive payload/attack-chain snippets. | Reframe into conceptual analysis, root-cause diagnostics, and defensive verification with zero prompt-injection triggers or offensive payloads. |

---

## 2. 2026 Internet Research & Benchmarking Findings

1. **AAIF `agentskills.io` Standard:** Enforces flat `skills/<name>/SKILL.md`, regex `^[a-z0-9]+(?:-[a-z0-9]+)*$` (1–64 chars matching directory), 3-tier progressive disclosure (Startup metadata ~50–100 tokens → Body `<500` lines → `references/` & `scripts/` on demand).
2. **DeepSeek Harness (`@deepseek-ai/dsh` `0.2.2-rc.5`) Runtime Conventions:** Verified directly from installed `@deepseek-ai/dsh-skill`, `@deepseek-ai/dsh-skill-office`, and `@deepseek-ai/dsh-package-manifest`:
   - Bundle plugins declare `"dsh": { "manifestVersion": 1, "bundle": { "patch": "./cordis.patch.yml" } }` and `"engines": { "dsh": ">=0.2.2-rc.1 <0.3.0" }`.
   - `ctx.skills.registerProvider()` registers lazy providers at `BUNDLED_SKILL_RANK` (`600`), allowing user `.dsh/skills/` (rank 100/400) overrides while providing `resourceBase` directory paths for progressive references.
   - Pre-building and committing `lib/` without a `prepare` script eliminates pnpm's `ERR_PNPM_GIT_DEP_PREPARE_NOT_ALLOWED` friction on `github:` installs.
3. **2026 CTF Coverage Gaps Identified:**
   - **Blockchain / Smart Contracts (`ctf-blockchain`):** Modern CTFs heavily test EVM/Solidity accounting, storage layout, access control, and invariant checks via Foundry (`cast`/`forge`), `slither`, and `halmos` (benchmarked against `guaidao2/CTF-SKILL` taxonomy; authored clean-room).
   - **Hardware / Firmware / RF (`ctf-hardware`):** Previously buried across bloated `ctf-misc` and `ctf-forensics`; warrants a dedicated skill covering `sigrok-cli`, `binwalk`, `unsquashfs`, `inspectrum`, and `urh`.
   - **Rejected Web Bloat:** Large aggregators (`VoltAgent/awesome-agent-skills`, `sickn33/agentic-awesome-skills`, `Eyadkelleh/awesome-skills-security`) were rejected due to mixed/unverified licenses, excessive token footprints, and bundled offensive web shells/wordlists incompatible with clean MIT packaging.

---

## 3. Complete Triage Matrix

### 3.1 Local Archive Skills (26 Raw Entries)

| # | Raw Skill Path | Source | Verdict | Target Skill | Reasoning & Modernization | License / Security |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `ctf-crypto` | `local` (`ljagiello`) | `MERGE` + `REWRITE` | `ctf-crypto` | Solid math coverage but 334 lines, 19 root `.md` files, ambiguous `pycrypto`, non-DSH frontmatter. Rewritten `<200` lines with `references/` + `scripts/crypto_triage.py` (`pycryptodome`, `sympy`, `z3`, `sage`). | MIT · Clear |
| 2 | `ctf-forensics` | `local` (`ljagiello`) | `MERGE` + `REWRITE` | `ctf-forensics` | 381 lines, legacy Volatility 2 (`vol.py`), Python 2 snippets, hardcoded home paths. Modernized to Volatility 3 (`vol -f`), `tshark`, Sleuth Kit, `steghide`/`zsteg`/`stegseek`, + `scripts/artifact_triage.py`. | MIT · Clear |
| 3 | `ctf-reverse` | `local` (`ljagiello`) | `MERGE` + `REWRITE` | `ctf-reverse` | 22 flat `.md` files, Python 2/home path rot, verbose 89-word description. Unified with `DSH-CTF-Mode` RE triage/Ghidra/Android methodology into `<200` lines + `scripts/binary_triage.py`. | MIT · Clear |
| 4 | `ctf-pwn` | `local` (`ljagiello`) | `MERGE` + `REWRITE` | `ctf-pwn` | 73 files with Python 2/home paths and raw exploit templates. Rewritten into concise analytical mitigation, memory-bug root-cause, and GDB/checksec verification workflow. | MIT · Clear |
| 5 | `ctf-web` | `local` (`ljagiello`) | `MERGE` + `REWRITE` | `ctf-web` | Broken `disable-model-invocation: true`, legacy dir-buster hints, prompt-injection text. Fixed flags, modernized to `ffuf`/`feroxbuster`/`httpx`/`curl`, focused on HTTP/auth/code-review analysis. | MIT · Clear |
| 6 | `ctf-osint` | `local` (`ljagiello`) | `REWRITE` | `ctf-osint` | Broken `disable-model-invocation: true` and Claude-only tool list. Rewritten into concise passive DNS/EXIF/archive/geolocation verification playbook with ethics scope checks. | MIT · Clear |
| 7 | `ctf-malware` | `local` (`ljagiello`) | `REWRITE` | `ctf-malware` | 5 broken links (`scripts-and-obfuscation.md` missing) and `disable-model-invocation: true`. Rewritten for safe static/sandboxed sample triage, deobfuscation analysis, and IOC/YARA concepts. | MIT · Clear |
| 8 | `ctf-misc` | `local` (`ljagiello`) | `MERGE` + `REWRITE` | `ctf-misc` | Violated 500-line cap (515 lines) and mixed RF/SDR with encodings/jails. Trimmed to `<160` lines, split RF/SDR into `ctf-hardware`, added `scripts/decode_chain.py`. | MIT · Clear |
| 9 | `ctf-ai-ml` | `local` (`ljagiello`) | `REWRITE` | `ctf-ai-ml` | Broken `disable-model-invocation: true` and raw prompt-injection strings. Rewritten for model-format safety (`safetensors`/ONNX/pickle), robustness analysis, and guardrail testing concepts. | MIT · Clear |
| 10 | `DSH-CTF-Mode/skills/ctf-crypto` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-crypto` | Duplicate slug in Chinese; retained its CRC-model & oracle-contract analytical rigor inside `ctf-crypto/references/` and `crypto_triage.py`. | MIT · Clear |
| 11 | `DSH-CTF-Mode/skills/ctf-web` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-web` | Duplicate slug in Chinese; folded WAF/allowlist differential analysis concepts into `ctf-web/references/`. | MIT · Clear |
| 12 | `DSH-CTF-Mode/skills/ctf-misc` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-misc` | Duplicate slug in Chinese; merged strict fallback-boundary framing ("do not use as universal catch-all") into `ctf-misc`. | MIT · Clear |
| 13 | `DSH-CTF-Mode/skills/traffic-analysis` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-forensics` | Strong PCAP stream-reassembly decision tree; consolidated into `ctf-forensics/references/network-and-pcap.md` to avoid startup token fragmentation. | MIT · Clear |
| 14 | `DSH-CTF-Mode/skills/re-triage` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-reverse` | Clean file-identification/packer-evidence triage checklist merged into `ctf-reverse` and `scripts/binary_triage.py`. | MIT · Clear |
| 15 | `DSH-CTF-Mode/skills/re-unpack` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-reverse` | Unpacking verification criteria merged into `ctf-reverse/references/dynamic-and-unpacking.md`. | MIT · Clear |
| 16 | `DSH-CTF-Mode/skills/re-dynamic` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-reverse` | GDB/Frida/Qiling observation-boundary discipline merged into `ctf-reverse/references/dynamic-and-unpacking.md`. | MIT · Clear |
| 17 | `DSH-CTF-Mode/skills/ghidra-core` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-reverse` | Dropped 105-file vendored `ghidra-rpc` engine (hardcoded paths, heavy runtime); kept headless Ghidra workflow concepts in `ctf-reverse/references/static-and-ghidra.md`. | MIT · Clear |
| 18 | `DSH-CTF-Mode/skills/ghidra-static` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-reverse` | Decompiler caveat & P-code width verification concepts merged into `ctf-reverse/references/static-and-ghidra.md`. | MIT · Clear |
| 19 | `DSH-CTF-Mode/skills/android-re` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-reverse` | APK/DEX/Manifest/JNI separation workflow merged into `ctf-reverse/references/android-and-bytecode.md`. | MIT · Clear |
| 20 | `DSH-CTF-Mode/skills/pwn-exploit` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-pwn` | Retained environment/libc/seccomp verification checklists; removed offensive exploit construction scripts. | MIT · Clear |
| 21 | `DSH-CTF-Mode/skills/vuln-audit` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-pwn` | Root-cause vulnerability verification and crash attribution principles merged into `ctf-pwn`. | MIT · Clear |
| 22 | `DSH-CTF-Mode/skills/ctf-mode` | `local` (`DSH-CTF-Mode`) | `MERGE` + `REWRITE` | `ctf-triage` | Clean entry routing concept rewritten in English for portable DSH sessions without host preset lock-in. | MIT · Clear |
| 23 | `DSH-CTF-Mode/skills/analysis-session` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-triage` | Evidence checkpoint & handoff structure distilled into `ctf-triage/references/evidence-ledger.md` without hardcoded paths. | MIT · Clear |
| 24 | `DSH-CTF-Mode/skills/analysis-memory` | `local` (`DSH-CTF-Mode`) | `MERGE` | `ctf-triage` | Fact-vs-hypothesis separation and failure-boundary logging folded into `ctf-triage`. | MIT · Clear |
| 25 | `DSH-CTF-Mode/skills/analysis-orchestration` | `local` (`DSH-CTF-Mode`) | `DROP` | — | Hard-coupled to proprietary DSH-CTF-Mode runtime daemon/hooks; fails standalone and confuses local LLMs. | MIT · Dropped |
| 26 | `DSH-CTF-Mode/skills/ctf-attack-chain` | `local` (`DSH-CTF-Mode`) | `DROP` | — | Multi-stage pivoting/privesc chaining outside safe analytical CTF skill boundaries; superseded by specialist category skills. | MIT · Dropped |

### 3.2 Internet Candidates & Gap Fills

| Candidate / Domain | Source | Verdict | Target Skill | Reasoning | License / Security |
| :--- | :--- | :--- | :--- | :--- | :--- |
| EVM / Solidity Smart Contract Analysis (`guaidao2/CTF-SKILL` gap benchmark) | `internet-inspired clean-room` | `ADD_NEW` | `ctf-blockchain` | Major 2026 CTF category absent from raw archive; authored clean-room around Foundry (`cast`/`forge`), `slither`, and `halmos`. | MIT · Clean-room |
| Embedded Firmware, Bus Protocols & RF/SDR (`sigrok-cli`/`urh`/`binwalk`) | `internet-inspired clean-room` | `ADD_NEW` | `ctf-hardware` | Separated from overloaded `ctf-misc`/`ctf-forensics` to improve local-LLM routing precision on firmware, VCD/UART/SPI/I2C, and IQ captures. | MIT · Clean-room |
| `Eyadkelleh/awesome-skills-security` | `internet` | `DROP` | — | Bundles offensive web shells and SecLists dumps; unsuitable for clean analytical MIT plugin. | Rejected |
| `VoltAgent/awesome-agent-skills` & `sickn33/agentic-awesome-skills` | `internet` | `DROP` | — | High startup token bloat and heterogeneous/unverified upstream licenses. | Rejected |

### 3.3 Verdict Totals

- **Local Skills Audited:** 26 (`KEEP`: 0 verbatim, `REWRITE`: 4 standalone, `MERGE`: 20 consolidated into 7 skills, `DROP`: 2)
- **Internet & Atlas Candidates Benchmarked:** CTF Tooling Atlas (23 sections + 7 appendices), Kali Everything, Ehekatl CTF Tools (`79/79` tools matched), `awesome-ctf`, `ctf-wiki`, and 2025–2026 competition archives (`ADD_NEW`: 12 clean-room specialist skills total, `DROP`: 2 bloated aggregators).
- **Final Shipped Flat Catalog (`v1.5.0`):** **23 AAIF-compliant skills** (`ctf-ai-ml`, `ctf-api`, `ctf-blockchain`, `ctf-cloud`, `ctf-crypto`, `ctf-forensics`, `ctf-game-vm`, `ctf-hardware`, `ctf-jail`, `ctf-live`, `ctf-malware`, `ctf-misc`, `ctf-mobile`, `ctf-network`, `ctf-osint`, `ctf-ppc`, `ctf-pwn`, `ctf-reverse`, `ctf-science`, `ctf-stego`, `ctf-triage`, `ctf-web`, `ctf-writeup`) covering **400+ CTF tools** across Linux/Kali, Windows/Active Directory, niche competition platforms (Game Boy `.gb`/`.gbc`, UEFI, CAN/UDS, RFID, mainframe/COBOL, retro 8-bit, ISBN/check-digits, quantum/bio/chem/astro/healthcare), live Attack-Defense/KotH, reproducible writeups, and curated online web tools (see [docs/TOOL_CATALOG.md](TOOL_CATALOG.md)).

---

## 4. Atelier Cockpit Documentation & Governance Audit

Verified on `2026-12-06` via `pnpm run check` (`tsc --noEmit`, `tsc`, `node scripts/validate-repo.mjs`), live `@deepseek-ai/cordis` + `@deepseek-ai/dsh-skill` integration, `dsh --dump-config` overlay check, and Atelier Cockpit blueprint validation:

- [x] `atelier.yaml` validates cleanly against `schema_version: 1` (`atelier.schema.json`, strict `additionalProperties: false`).
- [x] Every doc entrypoint declared in `atelier.yaml` (`README.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, `THIRD_PARTY_NOTICES.md`, `docs/ARCHITECTURE.md`, `docs/AUDIT_REPORT.md`, `docs/GUIDELINES.md`, `docs/TOOL_CATALOG.md`, `docs/USER_GUIDE.md`) and all 23 `skills/*/SKILL.md` paths exist on disk and match implemented code (0 Doc Drift).
- [x] `package.json`, `README.md`, `skills/*/SKILL.md`, and Git tags (`v1.6.0`) keep standard SemVer, `atelier.yaml` enforces internal 7-digit code alignment, and `CHANGELOG.md` matches the canonical single-current-release seven-section format with archived history in `docs/history/v1.0.0.md` through `docs/history/v1.8.2.md`.
- [x] All 23 `skills/*/SKILL.md` pass AAIF schema, the `<=150`-line validator cap, strict boolean DSH flag, relative link, and zero-host-path checks.
- [x] All 3 custom SVGs (`docs/assets/architecture.svg`, `skill-map.svg`, `install-flow.svg`) pass strict XML well-formedness checks with zero external URLs/CDNs.
- [x] All 10 bundled Python 3 scripts are executable, syntax-clean, portable, and pass `--help` plus a compile check; secret/PII/host-path scan passes with zero findings across all repository files.

---

## 5. v1.3.0 Delta Audit (2026-12-07)

Counts quoted in sections 5-7 are the snapshot taken at that release; the current counts are in sections 8 and 9.

Scope: the `ctf-jail` category gap, the machine-readable registry, validator v2, and the Phase 0 prompt-archive move.

### 5.1 New Skill & Gap Evidence

- `skills/ctf-jail/` is the 23rd skill: `references/jail-taxonomy-and-primitives.md`, `references/python-jail-escape-patterns.md`, `references/sandbox-audit-checklist.md`, and the stdlib-only `scripts/jail_static_matrix.py` (AST scan of blocked names, reachable imports, and attribute chains).
- Gap evidence: jail work was one table row in `skills/ctf-misc/SKILL.md:34` plus a single route line in `skills/ctf-triage/SKILL.md:52`, so the broadest catch-all skill absorbed a first-class category. Both rows now hand off to `ctf-jail`.
- `skills/ctf-ai-ml/references/llm-jailbreak-and-agent-safety.md` keeps model prompt-injection material in the AI/ML lane, separate from interpreter jails.

### 5.2 Source Verdicts (Abbreviated)

| Candidate | Verdict | Target | License |
| :--- | :--- | :--- | :--- |
| `naravid19/claude-ctf-skills` | `REFERENCE` | specialist routing pattern for `ctf-jail` | MIT |
| `mukul975/anthropic-cybersecurity-skills` | `REFERENCE` | `index.json` schema shape | MIT |
| `EvanThomasLuke/Awesome-AI-Hacking-Agents` | `REFERENCE` | agentic attack taxonomy for `ctf-jail` | MIT |
| `ctf-wiki.org`, `hacktricks.wiki`, PayloadsAllTheThings, SecLists | `LINK_ONLY` | tool references | CC BY-SA, no text reproduced |
| `ctf101.org` | `EXCLUDED` | probe returned HTTP 500 at audit time | link excluded |

### 5.3 Registry, Validator v2 & Housekeeping

- `index.json` is generated by `node scripts/generate-index.mjs` from the sorted `skills/*/SKILL.md` frontmatter with a fixed `generated_at`; `--check` fails on any drift, so hand edits are rejected.
- Validator v2 emits 21 rows. V1-V9 are unchanged; new rows: V10 disclosure linkage, V11 derived counts, V12 registry contract, V13 registry determinism, V14 docs-count drift, V15 prompt-archive hygiene, V16 zero workstation paths, V20 seven helper scripts; V17-V19 and V21 are the updated runtime, asset, locale, and secret rows.
- V16 and V21 skip `docs/prompts/local` explicitly; that skip is the one security-relevant exception, justified by the gitignore rule it protects.
- Helpers stay stdlib-only: all 7 scripts are executable, compile cleanly, answer `--help` offline, and never open a socket.
- Phase 0 moved planner prompts to the gitignored `docs/prompts/local/` (`sha256 cf4db700...` and `79095a0d...` re-verified after the move).
- Totals: **23 skills**, **23 categories** (22 domain/category skills including `ctf-triage` under `workflow`, plus `jail`), **7 Python helpers**, and **zero new runtime dependencies**.

---

## 6. v1.3.1 Delta Audit (2026-12-09)

Scope: DSH `0.2.3-alpha.2` compatibility, the Atelier governance block, docs parity, and the Track A host defect.

### 6.1 Compatibility Gap

- `engines.dsh` `>=0.2.2-rc.1 <0.3.0` admitted `0.2.3-alpha.2` only because `dsh-app-boot/lib/index.js:7986` sets `includePrerelease: true`; plain SemVer consumers saw a mismatch. Peer `@deepseek-ai/cordis` `~4.1.0` excluded the host's `4.2.0-alpha.3`.
- New ranges: `engines.dsh` and the `@deepseek-ai/dsh-skill` peer are `>=0.2.2-rc.1 <0.3.0-0 || >=0.2.3-alpha.0 <0.3.0-0`; the cordis peer is `^4.1.0 || ^4.2.0-alpha.1`. Dev pins: cordis `~4.2.0-alpha.1`, dsh-skill `0.2.3-alpha.2`.
- The `-0` upper bounds are load-bearing: plain `<0.3.0` admits `0.3.0-alpha.1` under `includePrerelease`, so the naive union was rejected.

### 6.2 API Surface

- `src/index.ts` needed no change: the `@deepseek-ai/dsh-skill` surface the plugin uses is identical in `0.2.2-rc.5` and `0.2.3-alpha.2`; the only addition is an unused `SkillError` export.
- Rebuild against the new dev pins leaves `lib/` byte-identical (`git status --short lib src` is empty).

### 6.3 Governance Block

- `atelier.yaml` gains `governance:` with adapters `codex`, `antigravity`, and `dsh`, `public_repo: true`, `sync_managed_blocks: true`, null defaults, and empty `private_leak_patterns`.
- Pre-check before enabling the public leak scan: zero `/home/` paths, RFC1918 addresses, `:8006`, `*-private`, or `atelier-cockpit` references in the tracked tree; `docs/prompts/local/` stays gitignored and the walker skips it.
- The validator's `allowedTop` grew to 9 keys, and the new compatibility row makes range regressions fail closed in both SemVer modes.

### 6.4 Track A Host Defect

- The global pnpm shim (`~/.local/lib/node_modules/pnpm/pnpm`) was a 4210-byte shebang-less placeholder; DSH spawns without a shell (`dsh-plugin-manager/lib/index.js:753`), so every install failed with `ENOEXEC`.
- `node ~/.local/lib/node_modules/pnpm/install.js` relinked the native binary; `spawnSync('pnpm', ['--version'])` now exits 0 with `12.25.1`. Reversible with `npm i -g pnpm@12.25.1 --ignore-scripts`.

## 7. v1.4.0 Delta Audit (2026-12-09)

### 7.1 Training Method

- 58 blind baseline runs under protocol v4: depth-2 solvers receive an opaque slug, a spoiler-stripped handout and nothing else; no web, no sealed hash, no challenge id. Verdicts are graded centrally by hash against the sealed manifest, and every solved run must ship a forward-reproducible `solve.sh` that the guard re-runs on the host.
- Six-run regression wave on previously solved handouts: 6/6 solved again, so the new gate rules cost no capability.
- Ten blind training runs on a separate split; the friction each leaf reports is folded back into the category recipes by a skills-only subagent, then re-verified by this gate.

### 7.2 Gate Precedence

- Five of six unsolved training leaves independently hit the same ambiguity: one handout looked like an absent file (invalid), an unpopulated secret (insufficient) and a service payout (insufficient) at once.
- The gate now orders the verdict table: a flag already present is invalid; an absent module on an offline win path is invalid; absent runtime data or a remote/metadata payout is insufficient with `needed_artifact`; only then proceed.

### 7.3 Content Added

- `skills/ctf-triage/references/handout-reachability-gate.md` (Step 0 for every category) and `skills/ctf-triage/references/tool-less-host-fallbacks.md`.
- Recipes from measured dead ends: known-plaintext key schedule, N-way fixed-IV recovery with a coverage gate, Wiener before lattice, stack-immediate payload tables, mount-less runner, small-text carve and render, custom containers without specifications.

### 7.4 Gate

- 24 validator rows: anti-flag-leak scan with a synthetic positive, per-skill disclosure budget, training-artifact exclusion, and the three rows that keep derived counts honest.
- `npm run check` -> 24 passed, 0 failed; `node scripts/generate-index.mjs --check` -> up to date; `atelierctl governance audit --repo .` -> exit 0.

---

## 8. v1.5.0 Delta Audit (2026-12-10)

Scope: measured-oracle grading, the cloud blind-solve wave, the rootless service substrate, and two skill folds.

### 8.1 Grading

- A verdict is decided by measured oracle class, in order: sealed canary digest, sealed `flag_sha256`, validator checker verdict, then forward reproduction for dynamic-flag items. A literal string match alone no longer grades a solve.
- Verdict rows merge by slug instead of replacing the file, and a placeholder-shaped candidate can never grade as a solve.

### 8.2 Corpus and Service Fleet

- 762 staged handouts (304 with a staged challenge tree) and 59 graded verdict rows: 33 solved, 26 ungradable or no-solve, each carrying `candidate_sha256` and the sealed canary digest it was checked against.
- Rootless service substrate on `127.0.0.1:<port>`: a fresh prefix- and length-preserving canary sealed outside the run directory, `CONNECTION_INFO.txt` as the only handed-over address, and a listener-authoritative health probe. 15 containers across two waves, zero canary bytes inside a solver workspace.

### 8.3 Skill Folds From Friction

- `skills/ctf-reverse/references/dynamic-and-unpacking.md`: UPX stubs whose section tables are destroyed - detect from the stub, parse with pyelftools, three unpack paths when `upx` is absent.
- `skills/ctf-reverse/references/static-and-ghidra.md`: the stack-immediate transform is read from the compare site (`not`/`neg`/`add`, not only a sibling XOR key).
- `skills/ctf-triage/references/handout-reachability-gate.md`: a baked fallback literal on the `fopen`-failure branch is the payout when well-formed, never `insufficient_handout`.

### 8.4 Gate

- 25 validator rows: `node scripts/validate-repo.mjs` -> 25 passed, 0 failed (after the two skill folds of this release).
- Routing query set: 92 rows, 23 skills x 4 query shapes, unique ids, every skill directory real.

### 8.5 Known Limitations

- The A/B sample is 3 validation rows per arm and is reported as inconclusive: all three arms produced byte-identical candidates on two of the three items, so no accuracy delta can be claimed.
- Sealed-final coverage is one arm only: the released pack solved 6 of the 7 sealed final items, so the final set measures the release but carries no cross-arm comparison.

---

## 9. v1.5.1 Documentation Refresh (2026-12-10)

Scope: prose, locale manifests, and version identity. No `skills/*/SKILL.md` body and no `src/` file changed.

### 9.1 Corrections

- Release identity: the README badge, both install URLs, the catalog heading and the changelog blurb were pinned at `v1.4.0` while `v1.5.0` was current; all now point at `v1.5.1`, where the entry tarball actually exists.
- Helper roster: README, USER_GUIDE, ARCHITECTURE, AUDIT_REPORT, TOOL_CATALOG and both locale manifests said 7 helpers; 10 exist. `patch_check.py` replays probe commands and `writeup_check.py` executes manifest steps and can write a redacted report, so the old "all read-only" claim is corrected to eight read-only plus those two.
- Line budgets: GUIDELINES, AGENTS, CONTRIBUTING and AUDIT_REPORT described a 250-line target with a 500-line hard cap; `scripts/validate-repo.mjs` enforces a 150-line cap on every `SKILL.md` and every `references/*.md`.
- Counts: reference guides 48+ -> 62, description limit `<=45` -> `<=55` words, `MERGE` targets 6 -> 7 skills.
- Contract details: the DSH engine range is the real union `>=0.2.2-rc.1 <0.3.0-0 || >=0.2.3-alpha.0 <0.3.0-0`; `dsh plugin allow-version` is shown with `--dsh-version <exact> --accept-risk`; `index.json` `generated_at` is documented as the pinned generator constant, not a release date.
- History: the archived list runs `docs/history/v1.0.0.md` through `docs/history/v1.5.0.md`, and sections 5-7 are marked as release-date snapshots.

### 9.2 Gate

- `pnpm run typecheck && pnpm run build` -> clean, `git diff --exit-code lib/` -> no drift.
- `pnpm run validate` -> 25 passed, 0 failed; `node scripts/generate-index.mjs --check` -> up to date; `python3 -m py_compile skills/*/scripts/*.py` -> clean.

---

## 10. v1.6.0 Skill Activation, Bundled Helpers & Live-Oracle Safeguards (2026-12-10)

Scope: `src/index.ts`, all 23 `skills/*/SKILL.md` descriptions, five new `skills/*/scripts/*.py` helpers, the release identity, and the evaluation harness under `docs/prompts/local/training-v1.6.0/`.

### 10.1 Changes

- Activation: `ACTIVATION_ORDER = 900` and `ACTIVATION_TEXT` register a `${providerName}/activation` system-prompt section through a guarded `ctx.effect`, so the catalogue arrives with an explicit instruction to load the matching skill before the first bash call on challenge artefacts. `inject` keeps `skills` first and appends `systemPrompt`.
- Descriptions: every `SKILL.md` description opens with an action trigger inside the validator budget (`descWords <= 55`, `desc.length <= 400`).
- Helpers: `der_ec.py`, `vm_recover.py`, `pwn_scaffold.py`, `pickle_forge.py` and `payload_shape.py` are standard-library only, unit tested (7/7 and 9/9) and invoked in one bash call through the skill returned `resourceBase.path`.
- Live-oracle rule: `ctf-triage` forbids submitting a remembered or public flag literal; `ctf-pwn` carries explicit exploit pacing; the five helper skills carry a checkpoint-discipline section.

### 10.2 Measured effect

- Paired evaluation, 36 graded runs over six sealed services at a 360 s cap: skill-load rate 83.3 % for the candidate against 0.0 % for `1.5.1`; canary-verified solves 6/18 against 8/18.
- Helper call rate stayed 0.000 in both arms: the activation change is measured, the helper preference is not.
- The solve difference rests on four discordant runs (exact McNemar p = 0.625), so this release is recorded as an activation change, not a capability gain.

### 10.3 Corrections and gate

- Helper roster: README said ten bundled scripts; fifteen ship. `docs/history/v1.5.1.md` keeps the previous changelog verbatim and `docs/prompts/INDEX.md` now registers the v1.6.0 plan and its seven prompts.
- Seven-command exit-0 gate: `pnpm install --frozen-lockfile`, `pnpm run check` (25 passed, 0 failed), `node scripts/generate-index.mjs --check`, `python3 -m py_compile` over all 15 scripts, `pnpm pack --dry-run`, `atelierctl governance audit --repo .` (9/9) and `atelier-daemon scan-secrets --all` - all exit 0.

---

## 11. v1.6.0 Post-Release Record (published 2026-12-10)

### 11.1 Published artefacts

- Commit `71d3391` (`release: v1.6.0 (1060000)`) on `main`; annotated tag `v1.6.0` (object `bb686d9`) pushed to `origin`.
- GitHub Release: https://github.com/PoloTheFirst/dsh-ctf-dabadaba-skills/releases/tag/v1.6.0 with asset `dsh-ctf-dabadaba-skills-1.6.0.tgz` (222 212 bytes, `sha256:f0d1b5717ba5ecd09737ace7698d86a3cedb63c7f9f051ba0a213806610ff402`).
- Every shipped surface pins `1.6.0` / `1060000`: `package.json`, `version.txt`, `atelier.yaml`, `index.json`, `CHANGELOG.md`, `README.md`, `docs/USER_GUIDE.md`, `docs/TOOL_CATALOG.md`, and the frontmatter of all 23 `skills/*/SKILL.md`.

### 11.2 Verification at publish

- Seven-command exit-0 gate: install, `pnpm run check` (25 passed, 0 failed), index check, `py_compile` over 15 scripts, `pnpm pack --dry-run`, `atelierctl governance audit --repo .` (9/9) and `atelier-daemon scan-secrets --all`.
- `lib/` rebuilds byte-identically from `src/`, `index.json` is byte-identical to generator output, and 214 relative links across 132 tracked Markdown files resolve.
- `atelierctl governance sync-preview --repo .` reports `has_changes: false` with `ssot_sha256 cdafa985db9e0e23`, so the three adapter files carry the current governance pin.

### 11.3 Empirical findings, epochs 1-6

- Activation: before the action-trigger descriptions and the `ACTIVATION_ORDER = 900` system-prompt section, 1 of 252 campaign sessions opened a `SKILL.md`; after them the paired evaluation measured a skill-load rate of 0.833 (30/36 graded runs) against 0.000 for `1.5.1`.
- Helper adoption is unresolved: `helper_call_rate` was 0.000 in Gate 0 (1/6) and 0.000 across all 36 paired runs (d40). The 15 helpers ship as documented capability, not demonstrated behaviour.
- Solve parity: over 360 s caps the candidate solved 6/18 sealed services against 8/18 for `1.5.1`; four runs were discordant (exact McNemar p = 0.625), so the release claims an activation change, not a capability gain.
- Harness defects found and fixed across the campaign: d19-d41 (synthetic 600 s rows, the jail wrapper newline, referenced flag-path staging, sealed-service restaging, per-arm `DSH_HOME` prompt cache, arm registration, resolved-cwd attribution, lazy usage-ledger flush).
- Cost: the campaign closed at 40.856 USD of a 51.0948 USD governor ceiling; a cached 12-run paired batch costs roughly 0.044-0.089 USD per run once the per-arm system prompt is warm.

### 11.4 Cockpit compliance

- `AGENTS.md` invariants 1-5 hold: scoped `@deepseek-ai/*` imports, flat AAIF layout with the 150-line budget, prebuilt `lib/` committed, pure SemVer on public surfaces with the numeric code confined to `atelier.yaml` and the changelog footer, and MIT-compatible analytical content with zero host paths or secrets.
- Documentation hygiene: the helper roster is 15 scripts across 11 skills; `docs/history/v1.5.1.md` reproduces the pre-release changelog byte for byte; the prompt index registers 30 local files.

## 12. v1.6.1 Plugin Details Document Fix (published 2026-12-11)

**Defect.** The DSH plugin page rendered a red `The plugin declares an invalid details file.` line instead of the plugin's long description.

**Root cause.** `locale/en.json` and `locale/zh.json` declared `meta.detail` as a prose sentence. The Host reads `meta.detail` as a relative Markdown path inside the package (`@deepseek-ai/dsh-plugin-detail/lib/index.js`, `detailPath()`), raises `DetailFailure` with reason `invalid` when the value is not such a path, and answers `plugin-manager/detail-unavailable` with that reason; the client maps it to `detailInvalid` (`dsh-client-ui-plugin-manager/src/client/BundleDetailSection.tsx`). The README fallback runs only when `meta.detail` is absent, so the prose value suppressed it.

**Reproduction.** `readPackageDocument(localFiles(<repo>, '1.6.0'), '', ['en'], 4000000)` raised `DetailFailure` with the message `locale/en.json: meta.detail must name a Markdown file`. After the fix the same call returns `{ origin: 'readme', path: 'README.md' }`.

**Fix.** Both locale files declare `"detail": "README.md"`, a path `files` already packs. The release identity moves to `1.6.1` / `1060100`; `v1.6.0` stays published with the defect and `docs/history/v1.6.0.md` archives its changelog verbatim.

**Verification.** The seven-command exit-0 gate passes on `1.6.1`: install, `pnpm run check` (25 passed, 0 failed), index check, `py_compile` over 15 scripts, `pnpm pack --dry-run` producing `dsh-ctf-dabadaba-skills-1.6.1.tgz`, `atelierctl governance audit --repo .` (9 passed, 0 failed) and `atelier-daemon scan-secrets --all`.

## 13. v1.7.0 Flag Ledger & Endgame Discipline (2026-12-11)

**Scope.** `skills/ctf-writeup/scripts/flag_ledger.py`, the `Step 4` time-budget section in `skills/ctf-triage/SKILL.md`, the ledger section in `skills/ctf-writeup/SKILL.md`, the 15 → 16 helper roster, and the `1.7.0` / `1070000` identity.

**Why.** A 48-hour jeopardy is a breadth game judged on the scoreboard, and its two cheapest failure modes are submitting a guessed or remembered literal and finishing with verified flags that were never submitted. The ledger makes the first impossible to record as solved; the endgame rule addresses the second.

**Design.** `add` writes an append-only JSONL row containing the challenge, module, candidate SHA-256 and length — never the literal. `verify` marks the latest row verified only when handed an evidence path that exists or a `text:<note>` claim. `report --strict` renders a Markdown table and exits non-zero while any challenge is unverified. The helper is standard-library only and path-parameterised, so the ledger lives in the solver's working directory.

**Verification.** Ledger smoke test exercised add → verify (rejected without evidence, accepted with a file and with `text:`) → `report --strict` returning zero; `--help` lists all four subcommands; the seven-command exit-0 gate passed and `pnpm pack --dry-run` produced `dsh-ctf-dabadaba-skills-1.7.0.tgz`.

**Limits.** The time-budget text is guidance and cannot be measured outside a multi-hour event; `helper_call_rate` remains 0.000 across every graded run to date, so adoption is unproven; and `text:<note>` evidence is an operator claim, not proof.

## 14. v1.8.0 Reference Gap Audit & Distillation (2026-12-11)

**Input.** `dsh-redteam-model` (SeaOf0, MIT) ships a CTF preset whose `refs/` tree holds 125 Markdown files and 60,946 lines across ten categories: web 23, crypto 20, reverse 20, pwn 19, forensics 15, misc 13, ai-ml 4, malware 4, osint 4, writeup 1, plus a `solve-challenge` entry. This repository shipped 62 references at 17–149 lines each before this release.

**Gap.** Only two filenames overlap (`disk-and-memory.md`, `geolocation-and-media.md`), so the corpora are independent. The largest depth gaps were web (23 vs 3), crypto (20 vs 4), pwn (19 vs 3), reverse (20 vs 5) and forensics (15 vs 3). Verbatim import is impossible under this repository's rules: only 12 of the upstream files are ≤150 lines, and the validator caps every reference at 150.

**Method.** Read the upstream category structure and headings, selected topics this repository covered thinnest, and rewrote each as a compact reference at 61–89 lines: web injection/server-side, web auth/client/desync, crypto PRNG and RSA ladder, pwn heap and format strings, reverse anti-analysis and VM, forensics Windows and network. Every file carries a `Sources:` line, and `THIRD_PARTY_NOTICES.md` records the upstream project, author and MIT licence.

**Verification.** `pnpm run check` passes 25/25 with 68 references, each ≤150 lines; every new file is linked from its `SKILL.md`; the seven-command exit-0 gate passes and the package packs as `dsh-ctf-dabadaba-skills-1.8.0.tgz`.

**Backlog not imported.** Exotic algebraic structures, ZKP construction depth, kernel exploitation depth, CAD/3D forensics, CTFd platform automation, and the module-routing table. Each needs its own distillation pass rather than a bulk copy.

## 15. v1.8.1 Documentation Accuracy Pass (2026-12-11)

**Defects closed.** Two documentation surfaces had drifted from the shipped tree: `README.md` claimed fifteen helper scripts while sixteen ship (the count was last corrected before `flag_ledger.py` landed), and `docs/USER_GUIDE.md` still described the original ten-script roster with the old read-only classification. `docs/prompts/INDEX.md` separately advertised a validation command (`tools/prompts_index.py --check`) that cannot pass here, because that tool enumerates git-tracked files while this repository requires `docs/prompts/local/` to be gitignored.

**Corrections.** README headline 15 -> 16; README `ctf-web` and `ctf-writeup` rows rewritten to describe injection/auth/desync classes and the verified-only flag ledger; USER_GUIDE roster rewritten to sixteen scripts with the classification that matches the code (ten read-only analyzers, `der_ec.py`/`pwn_scaffold.py`/`pickle_forge.py` writing only to an explicit `--out`, `flag_ledger.py` appending digests to a ledger, and the two executors); INDEX validation paragraph replaced with the working-tree rule.

**Packaged-artefact check.** The published `1.8.0` tarball embedded the pre-correction documents. This release rebuilds the package after the corrections, and the artefact was inspected directly: `package/README.md` inside `dsh-ctf-dabadaba-skills-1.8.1.tgz` states sixteen helpers and sixty-eight reference guides. The user guide is repository documentation and is not in the package payload, whose `files` list ships only the root `README.md`, `LICENSE` and `THIRD_PARTY_NOTICES.md`.

**Verification.** `pnpm run check` 25 passed / 0 failed (68 references <= 150 lines, 23 frontmatter versions at `1.8.1`, changelog contract), `generate-index.mjs --check` up to date, `py_compile` over 16 helpers, governance audit 9 passed / 0 failed, secret scan clean, and the seven-command exit-0 gate green on the release commit.

**Scope note.** Documentation only: no `src/`, skill body, helper or plugin behaviour changed. Sections 5-14 remain dated snapshots of their release dates.

## 16. v1.8.2 Governance, Lint and Release-Integrity Restoration (2026-12-13)

**Defects closed.** Six static governance findings remained after the v1.8.1 pass: three `ATELIER-POL-004` findings (no native ESLint profile, no Ruff/mypy profile, no lint declaration or linter floors), one `ATELIER-CI-001` finding (the workflow did not execute formatting, lint and tests together), one `ATELIER-REL-001` finding (the active changelog lacked the required introduction) and one `ATELIER-REL-002` finding (the annotated tag pointed at the parent of the local administrative commit).

**Corrections.** The canonical Atelier `eslint.config.mjs` flat profile and `pyproject.toml` Ruff/mypy profile now live at the repository root, with the locked linter floors (`eslint 10.17.0`, `typescript-eslint 8.75.0`, the JSON/CSS/Markdown plugins and `globals`) in `package.json` and `pnpm-lock.yaml`. `package.json` gains zero-warning `lint`, `format:check`, `lint:python` and `test` commands. The combined GitHub Actions gate installs the locked dependencies and native tools, then runs Ruff formatting, Taplo formatting, ESLint, Ruff lint, mypy, TypeScript typecheck, the plugin build with a clean-`lib/` diff check, and the full repository validation suite. The six findings were fixed without weakening a test: percent-format style, exception hygiene, typing and Markdown heading/label issues were corrected, and the archived v1.8.1 changelog was preserved byte-for-byte as `docs/history/v1.8.1.md`.

**Verification.** `pnpm run test` 26 passed / 0 failed; `pnpm run lint` zero errors; `ruff check` and `mypy` zero findings across the 16 bundled helpers; `ruff format --check` and `taplo format --check` clean; `pnpm run typecheck` and `pnpm run build` clean with `lib/` matching the committed build. `atelierctl lint --all` zero errors and `atelierctl governance audit --repo .` zero failed checks on the release commit. The documentation catalog, inventory, version register and file index were regenerated for `1.8.2`.

**Scope note.** Tooling and documentation release: skill bodies and helper behaviour are unchanged apart from formatting and typing-preserving fixes. The v1.8.1 tag and GitHub release remain untouched.

## 17. v1.8.3 DeepSeek Harness 0.3.0-rc.3 Compatibility (2026-12-17)

**Trigger.** The workstation moved to DSH 0.3.0-rc.3. At boot the runtime skipped this bundle: `Plugin dsh-ctf-dabadaba-skills@1.8.1 is incompatible with dsh 0.3.0-rc.3: requirements {"engines.dsh":">=0.2.2-rc.1 <0.3.0-0 || >=0.2.3-alpha.0 <0.3.0-0"}` (dsh-app-boot evaluates `engines.dsh` with `includePrerelease: true`, and `<0.3.0-0` excludes every 0.3.0 prerelease).

**Change.** `engines.dsh` and the `@deepseek-ai/dsh-skill` peer gained `|| >=0.3.0-rc.0 <0.4.0-0`. The dev toolchain follows the runtime: `@deepseek-ai/dsh-skill` `0.3.0-rc.3`, `@deepseek-ai/cordis` `4.2.1`, `@deepseek-ai/schemastery` `~3.20.1`. The validator compatibility matrix accepts `0.3.0-rc.3`/`0.3.0` and cordis `4.2.1`, and still rejects `0.3.0-alpha.1`, `0.2.1`, `1.0.0` and cordis `5.0.0` under both plain and pre-release evaluation.

**API review.** The `@deepseek-ai/dsh-skill` surface the plugin uses is additive between 0.2.3-alpha.2 and 0.3.0-rc.3 (`SkillResourceBase.host` and `SkillLookupOptions.host` are new optional fields; `BUNDLED_SKILL_RANK`, `isSkillName`, `SkillProvider` and `SkillRegistry` are unchanged), and the `systemPrompt.section({ name, order, text })` shape is unchanged, so `src/index.ts` needed no code change.

**Verification.** Semver matrix green; `pnpm run typecheck`, `pnpm run build`, `pnpm run validate` (25/0), `pnpm run lint`, `pnpm run format:check`, `pnpm run lint:python` all pass; `atelierctl lint --repo .` 0 errors and governance audit 10/10; the packed tarball installed into a scratch profile on DSH 0.3.0-rc.3 boots with no `skipping profile bundle` warning for this plugin.

**Limits.** No full solving session was run on DSH 0.3.0-rc.3, and other installed plugins with the old range (for example `@michengai/dsh-code-review@1.0.18`) remain skipped by the runtime independently.
