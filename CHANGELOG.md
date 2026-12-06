## v1.2.0 (2026-12-06)

# Rename to dsh-ctf-dabadaba-skills and integrate 22-skill CTF Tooling Atlas (400+ tools)

Renamed the plugin and repository to `dsh-ctf-dabadaba-skills` across all manifests, code, diagrams, and release history from `v1.0.0` onward, and expanded the catalog from 12 to 22 specialized AAIF skills integrating the complete CTF Tooling Atlas, Kali Linux Everything, Ehekatl CTF Tools, Windows/AD, niche retro/hardware/scientific domains, live Attack-Defense/KotH operations, reproducible writeups, and curated online web tools.

### Added

- Added 10 dedicated specialist skills with progressive `references/` playbooks: `ctf-network` (with `scripts/pcap_triage.py` and ICS/SCADA reference), `ctf-stego`, `ctf-mobile` (Android/iOS/Flutter/React Native), `ctf-api` (with `scripts/jwt_inspect.py`), `ctf-cloud` (Docker/OCI/Kubernetes/IAM/Active Directory), `ctf-game-vm` (Game Boy `.gb`/`.gbc` SM83 via `GhidraBoy`/`PyBoy`/`SameBoy`, full retro console/emulator matrix, Unity/Godot/GameMaker/Flash, SPIR-V, custom VMs), `ctf-ppc` (algorithms/CP-SAT/LP/profiling), `ctf-science` (Quantum `Qiskit`/`stim`, Bioinformatics, Chemistry `RDKit`, Astronomy `Astropy`/`uproot`, Healthcare `pydicom`/FHIR), `ctf-live` (Attack-Defense/KotH SLA-first defense & patching), and `ctf-writeup` (10-section evidence & disclosure template).
- Added master 400+ tool index and base-image smoke-test script in [docs/TOOL_CATALOG.md](docs/TOOL_CATALOG.md), artifact-to-tool routing matrix in [skills/ctf-triage/references/artifact-selection-matrix.md](skills/ctf-triage/references/artifact-selection-matrix.md), online tools index in [skills/ctf-triage/references/online-tools-index.md](skills/ctf-triage/references/online-tools-index.md), and mainframe/retro 8-bit reversing guide in [skills/ctf-reverse/references/mainframe-and-retro-8bit.md](skills/ctf-reverse/references/mainframe-and-retro-8bit.md).
- Expanded `src/index.ts` `Config` schema (`CTF_CATEGORIES`) to all 22 category toggles and archived `v1.1.0` notes under `docs/history/v1.1.0.md`.

### Changed

- Renamed plugin package, Cordis ID, provider default, GitHub repository (`PoloTheFirst/dsh-ctf-dabadaba-skills`), `atelier.yaml`, SVGs, locales, documentation, and historical release records (`v1.0.0` and `v1.1.0`) to `dsh-ctf-dabadaba-skills`.
- Deeply upgraded all 12 original skills (`ctf-triage`, `ctf-crypto`, `ctf-forensics`, `ctf-reverse`, `ctf-pwn`, `ctf-web`, `ctf-osint`, `ctf-malware`, `ctf-misc`, `ctf-ai-ml`, `ctf-blockchain`, `ctf-hardware`) to `1.2.0` covering Eric Zimmerman DFIR tools, UEFI/BIOS, automotive CAN/UDS, smart cards/RFID, satellites, V8 `d8`, macOS Mach-O, Bitcoin, PQC/ZKP, and ISBN/bibliographic validation.
- Updated `docs/assets/skill-map.svg`, `docs/assets/architecture.svg`, `docs/assets/install-flow.svg`, `README.md`, `docs/USER_GUIDE.md`, `docs/AUDIT_REPORT.md`, `locale/{en,zh}.json`, `version.txt`, and `atelier.yaml` (`1020000`) for `v1.2.0`.

### Fixed

- Removed superseded duplicate reference files from `ctf-forensics` and `ctf-reverse` after promoting PCAP, steganography, and mobile analysis into dedicated skills.

### Removed

- Removed legacy `skills/ctf-forensics/references/network-and-pcap.md`, `skills/ctf-forensics/references/stego-and-media.md`, and `skills/ctf-reverse/references/android-and-bytecode.md` (superseded by `ctf-network`, `ctf-stego`, and `ctf-mobile`).

### Tests

- Passed `pnpm run typecheck` (`tsc --noEmit`), `pnpm run build` (`tsc`), and `node scripts/validate-repo.mjs`, verifying all 22 flat `SKILL.md` files, 6 stdlib Python 3 helper scripts, compiled `lib/index.js` filtering/lazy-load/disposal (`22` unfiltered, `20` filtered), XML SVGs, 180x180 PNG icon, bilingual locales, and secret/host-path hygiene.
- Passed live `@deepseek-ai/cordis` + `@deepseek-ai/dsh-skill` integration (`22` skills mounted, `0` after dispose), `dsh --profile web --patch <overlay> --dump-config`, and CLI smoke tests on `pcap_triage.py` and `jwt_inspect.py`.

### Verified

- Verified prebuilt `dsh-ctf-dabadaba-skills-1.2.0.tgz` via `pnpm pack`, `atelier-daemon scan-secrets --all` (0 findings), Atelier Cockpit `bcm-changelog-contract` audit, and GitHub Actions CI on `main`.
- Updated `awesome-dsh-plugin` PR #21396 to `data/plugins/PoloTheFirst__dsh-ctf-dabadaba-skills.yml` pointing at `v1.2.0` with refreshed bilingual descriptions and icon/tarball URLs.

### Known limitations

- Optional external domain binaries (Ghidra, Volatility 3, Foundry, Kali metapackages, Wine, `sigrok-cli`, `iverilog`, Qiskit/Biopython/RDKit) must be installed on the operator's workstation as documented in `docs/TOOL_CATALOG.md`.

**Version code/name: 1020000 / 1.2.0.**
