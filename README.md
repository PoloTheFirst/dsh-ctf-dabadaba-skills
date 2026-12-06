# dsh-ctf-skills

[![Release](https://img.shields.io/badge/release-v1.1.0-0ea5e9)](https://github.com/PoloTheFirst/dsh-ctf-skills/releases/tag/v1.1.0)
[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE)
[![DSH](https://img.shields.io/badge/DeepSeek%20Harness-0.2.2%2B-6366f1)](https://github.com/deepseek-ai/deepseek-harness)
[![Agent Skills](https://img.shields.io/badge/AAIF-agentskills.io%20v1-f59e0b)](https://agentskills.io/)

Curated, AAIF `agentskills.io`-compliant Capture The Flag (CTF) security analysis skills packaged as a ready-to-install **DeepSeek Harness (DSH)** Cordis plugin bundle—and directly usable as standalone `.dsh/skills/` or `.agents/skills/` directories.

Built for deterministic, low-token performance across both frontier models and local cybersecurity models.

---

## Architecture Overview

![DSH CTF Skills Plugin Architecture](docs/assets/architecture.svg)

---

## Skill Taxonomy

![DSH CTF Skills Categorized Taxonomy](docs/assets/skill-map.svg)

---

## Quick Commands

```bash
# Install prebuilt release tarball (zero-build, recommended for CLI)
dsh plugin --profile web add https://github.com/PoloTheFirst/dsh-ctf-skills/releases/download/v1.1.0/dsh-ctf-skills-1.1.0.tgz

# Or install directly from GitHub source
dsh plugin --profile web add github:PoloTheFirst/dsh-ctf-skills#main

# Verify the composed profile config without launching a session
dsh --profile web --dump-config

# Local contributor verification
pnpm install --frozen-lockfile && pnpm run check
```

---

## Installation

![DSH CTF Skills Installation Flows](docs/assets/install-flow.svg)

### 1. DSH Market or DSH Plugin Bundle (Recommended)

- **DSH Market (`dshmarket`):** Open **Plugins → Plugin Market** in DSH Desktop or `dsh web`, search for `dsh-ctf-skills` (submitted to `awesome-dsh-plugin`), and click **Install**.
- **Prebuilt Release Tarball (CLI, zero build step):**
  ```bash
  dsh plugin --profile web add https://github.com/PoloTheFirst/dsh-ctf-skills/releases/download/v1.1.0/dsh-ctf-skills-1.1.0.tgz
  ```
- **GitHub Source (CLI or DSH Desktop → Settings → Plugins → Repository source):**
  ```bash
  dsh plugin --profile web add github:PoloTheFirst/dsh-ctf-skills#main
  ```

Because prebuilt `lib/` output, `assets/icon-180.png`, and `locale/*.json` are packaged directly, DSH mounts `dsh-ctf-skills` automatically via `dsh.bundle.patch` (`cordis.patch.yml`) with zero build-script friction.

### 2. Ephemeral `--patch` Overlay

Clone locally and pass a temporary overlay patch (see [docs/USER_GUIDE.md](docs/USER_GUIDE.md)):

```bash
dsh --profile web --patch ./local-ctf.patch.yml
```

### 3. Standalone AAIF Drop-In (No Plugin Required)

Copy any or all folders under `skills/` straight into your project or user skill root:

```bash
cp -r skills/* ~/.dsh/skills/
# or per-project:
cp -r skills/* ./.agents/skills/
```

---

## Curated Skill Catalog (`v1.1.0`)

| Skill | Category | Purpose | Key CLI Prerequisites | Origin / Status |
| :--- | :--- | :--- | :--- | :--- |
| [`ctf-triage`](skills/ctf-triage/SKILL.md) | `workflow` | Read-only artifact intake, routing matrix, and evidence ledger | `python3`, `file`, `sha256sum` | Merged & Rewritten |
| [`ctf-crypto`](skills/ctf-crypto/SKILL.md) | `crypto` | RSA, symmetric modes, ECC, lattices, PRNG, ZKP + `crypto_triage.py` | `python3`, `pycryptodome`, `sympy`, `gmpy2`, `z3`, `sage` | Merged & Rewritten |
| [`ctf-forensics`](skills/ctf-forensics/SKILL.md) | `forensics` | Volatility 3 RAM, Sleuth Kit disk, `tshark` PCAP, stego + `artifact_triage.py` | `python3`, `vol`, `tshark`, `mmls`/`fls`/`icat`, `binwalk`, `exiftool`, `steghide`, `zsteg` | Merged & Rewritten |
| [`ctf-reverse`](skills/ctf-reverse/SKILL.md) | `reverse` | Static/dynamic RE, headless Ghidra, APK/WASM + `binary_triage.py` | `python3`, `ghidra`, `radare2`, `gdb`, `jadx`, `apktool`, `wasm2wat`, `z3` | Merged & Rewritten |
| [`ctf-pwn`](skills/ctf-pwn/SKILL.md) | `pwn` | Binary mitigations, libc/seccomp parity, memory root-cause & GDB triage | `python3`, `gdb`, `checksec`, `readelf`, `patchelf`, `seccomp-tools` | Merged & Rewritten |
| [`ctf-web`](skills/ctf-web/SKILL.md) | `web` | HTTP/API mapping, JWT/OAuth/session audit, proxy differentials & code review | `curl`, `jq`, `ffuf`/`feroxbuster`, `httpx`, `python3` | Merged & Rewritten |
| [`ctf-osint`](skills/ctf-osint/SKILL.md) | `osint` | Passive DNS/WHOIS/CT logs, Wayback CDX, EXIF & visual geolocation | `curl`, `dig`, `whois`, `exiftool`, `jq`, `python3` | Rewritten |
| [`ctf-malware`](skills/ctf-malware/SKILL.md) | `malware` | Static PE/ELF/macro/script triage, offline deobfuscation & YARA hygiene | `python3`, `file`, `strings`, `olevba`, `capa`, `yara` | Rewritten |
| [`ctf-misc`](skills/ctf-misc/SKILL.md) | `misc` | Multi-layer encodings, QR/barcodes, Z3 puzzles, jails + `decode_chain.py` | `python3`, `z3`, `zbarimg`, `sox` | Merged & Rewritten |
| [`ctf-ai-ml`](skills/ctf-ai-ml/SKILL.md) | `ai-ml` | Safe `.safetensors`/ONNX/pickle intake, robustness & LLM guardrail testing | `python3`, `numpy`, `safetensors`, `onnx`, `garak` | Rewritten |
| [`ctf-blockchain`](skills/ctf-blockchain/SKILL.md) | `blockchain` | EVM/Solidity storage slots, ABI invariants, access control & accounting audit | `forge`, `cast`, `anvil`, `slither`, `halmos` | Added (Clean-Room) |
| [`ctf-hardware`](skills/ctf-hardware/SKILL.md) | `hardware` | Firmware extraction, `sigrok-cli` UART/SPI/I2C/CAN, RF/SDR IQ DSP | `python3`, `binwalk`, `unsquashfs`, `sigrok-cli`, `inspectrum`, `urh` | Added (Clean-Room) |

---

## Authorized-Use & CTF Ethics Notice

All skills, references, and analytical scripts in `dsh-ctf-skills` are strictly for **authorized Capture The Flag competitions, isolated lab exercises, defensive code review, and security education**. Do not run active discovery or testing against systems without explicit authorization. See [SECURITY.md](SECURITY.md) for scope and reporting guidelines.

---

## Documentation

- [User Guide](docs/USER_GUIDE.md) — Linux tool installation (Arch/CachyOS & Debian/Ubuntu), plugin configuration, and troubleshooting.
- [Architecture](docs/ARCHITECTURE.md) — Cordis lifecycle, rank precedence, and trust boundaries.
- [Authoring Guidelines](docs/GUIDELINES.md) — AAIF `SKILL.md` rules, token budgets, and script portability standards.
- [Audit Report](docs/AUDIT_REPORT.md) — Full 26-skill raw triage matrix, 2026 benchmarks, and compliance checklist.
- [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Security Policy](SECURITY.md) · [Third-Party Notices](THIRD_PARTY_NOTICES.md)
