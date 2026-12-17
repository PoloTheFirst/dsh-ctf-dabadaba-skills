# dsh-ctf-dabadaba-skills

[![Release](https://img.shields.io/badge/release-v1.8.3-0ea5e9)](https://github.com/PoloTheFirst/dsh-ctf-dabadaba-skills/releases/tag/v1.8.3)
[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE)
[![DSH](https://img.shields.io/badge/DeepSeek%20Harness-0.2.2%2B%20%7C%200.3.x-6366f1)](https://github.com/deepseek-ai/deepseek-harness)
[![Agent Skills](https://img.shields.io/badge/AAIF-agentskills.io%20v1-f59e0b)](https://agentskills.io/)

Curated, AAIF `agentskills.io`-compliant Capture The Flag (CTF) security analysis skills packaged as a ready-to-install **DeepSeek Harness (DSH)** Cordis plugin bundle—and directly usable as standalone `.dsh/skills/` or `.agents/skills/` directories.

Ships **23 scenario-driven skills**, **68 progressive reference guides**, **16 standard-library Python 3 helper scripts**, and coverage for **400+ Linux/Kali, Windows/AD, niche (Game Boy `.gbc`, UEFI, CAN/UDS, RFID, mainframe/COBOL, retro 8-bit, ISBN, quantum/bio/science), live A&D, and online web CTF tools**—while keeping startup `SKILL.md` prompts concise for both frontier and local models.

---

## Architecture Overview

![DSH CTF Dabadaba Skills Plugin Architecture](docs/assets/architecture.svg)

---

## Skill Taxonomy (`23` Skills · `400+` Tools)

![DSH CTF Dabadaba Skills Categorized Taxonomy](docs/assets/skill-map.svg)

---

## Quick Commands

```bash
# Install prebuilt release tarball (zero-build, recommended for CLI)
dsh plugin --profile web add https://github.com/PoloTheFirst/dsh-ctf-dabadaba-skills/releases/download/v1.8.3/dsh-ctf-dabadaba-skills-1.8.3.tgz

# Or install directly from GitHub source
dsh plugin --profile web add github:PoloTheFirst/dsh-ctf-dabadaba-skills#main

# Verify the composed profile config without launching a session
dsh --profile web --dump-config

# Local contributor verification
pnpm install --frozen-lockfile && pnpm run check
```

---

## Installation

![DSH CTF Dabadaba Skills Installation Flows](docs/assets/install-flow.svg)

### 1. DSH Market or DSH Plugin Bundle (Recommended)

- **DSH Market (`dshmarket`):** Open **Plugins → Plugin Market** in DSH Desktop or `dsh web`, search for `dsh-ctf-dabadaba-skills` (submitted via `awesome-dsh-plugin`), and click **Install**.
- **Prebuilt Release Tarball (CLI, zero build step):**
  ```bash
  dsh plugin --profile web add https://github.com/PoloTheFirst/dsh-ctf-dabadaba-skills/releases/download/v1.8.3/dsh-ctf-dabadaba-skills-1.8.3.tgz
  ```
- **GitHub Source (CLI or DSH Desktop → Settings → Plugins → Repository source):**
  ```bash
  dsh plugin --profile web add github:PoloTheFirst/dsh-ctf-dabadaba-skills#main
  ```

### 2. Ephemeral `--patch` Overlay

Clone locally and pass a temporary overlay patch (see [docs/USER_GUIDE.md](docs/USER_GUIDE.md)):

```bash
dsh --profile web --patch ./local-ctf.patch.yml
```

### 3. Standalone AAIF Drop-In (No Plugin Required)

```bash
cp -r skills/* ~/.dsh/skills/
# or per-project:
cp -r skills/* ./.agents/skills/
```

See [CHANGELOG.md](CHANGELOG.md) for what changed in v1.8.3: the plugin now declares and loads on DeepSeek Harness 0.3.0-rc.3 (its engines and skill-peer ranges cover the 0.3.0 release candidates and stable line), with the dev toolchain moved to the matching dsh-skill, cordis and schemastery releases.

---

## Curated Skill Catalog (`v1.8.3`)

See [docs/TOOL_CATALOG.md](docs/TOOL_CATALOG.md) for the complete 400+ tool cross-reference, Atlas smoke-test script, and Kali/Arch/Debian/Python install commands.

| Skill | Category | Competition Scenarios & Highlights | Key CLI & Online Tools |
| :--- | :--- | :--- | :--- |
| [`ctf-triage`](skills/ctf-triage/SKILL.md) | `workflow` | 23-skill router, 15-minute intake, artifact matrix, capability probes, evidence ledger, online tool index, `ctf-jail` hand-off | `file`, `TrID`, `sha256sum`, `7z`, `Kaitai Struct`, `fq`, `ImHex`, CyberChef |
| [`ctf-crypto`](skills/ctf-crypto/SKILL.md) | `crypto` | Hashes/KDF/TLS/SSH/PGP, classical/Enigma, RSA/factoring, symmetric/CRC/ZIP, PRNG, ECC, lattices, PQC, ZKP + `crypto_triage.py` | `SageMath`, `PARI/GP`, `flatter`, `fpylll`, `RsaCtfTool`, `bkcrack`, `hashcat`, `liboqs`, `circom`/`gnark`, Magma, FactorDB |
| [`ctf-forensics`](skills/ctf-forensics/SKILL.md) | `forensics` | RAM dumps, disk carving, Eric Zimmerman Windows suite, Linux/macOS DFIR, SQLite/ESE/MDB, PDF/Office/Git/G-code + `artifact_triage.py` | `Volatility 3`, `MemProcFS`, `Sleuth Kit`, `Autopsy`, `EvtxECmd`/`MFTECmd`, `Chainsaw`, `Hayabusa`, `Plaso`, `mac_apt`, `qpdf`, `unblob` |
| [`ctf-network`](skills/ctf-network/SKILL.md) | `network` | PCAP/PCAPNG stats, HTTP/SMB/VoIP carving, DNS/ICMP tunnels, TLS/WPA, USB/BLE & ICS/SCADA (Modbus/S7/BACnet/DNP3) + `pcap_triage.py` | `capinfos`, `Wireshark`/`tshark`, `Scapy`/`dpkt`, `Zeek`, `Suricata`, `NetworkMiner`, `aircrack-ng`, `pymodbus`, PacketTotal |
| [`ctf-stego`](skills/ctf-stego/SKILL.md) | `stego` | PNG/JPEG/BMP/GIF bit planes & ELA, audio spectrograms/DTMF/SSTV, video containers, Unicode/zwsp, polyglots & QR/OCR | `ExifTool`, `ImageMagick`, `pngcheck`, `zsteg`, `StegOnline`, `AperiSolve`, `steghide`, `Audacity`, `Spek`, `mkvtoolnix`, `zwsp-steg`, `pyzbar` |
| [`ctf-reverse`](skills/ctf-reverse/SKILL.md) | `reverse` | Native ELF/PE/Mach-O, Windows PE/Win32, Go/Rust/Swift/.NET/JVM/Python/WASM/BEAM, Mainframe/COBOL/EBCDIC, retro 8-bit + `binary_triage.py` | `Ghidra`, `IDA`, `Binary Ninja`, `Hopper`, `r2`/`Rizin`, `wine`/`Speakeasy`/`Qiling`, `ILSpy`, `Recaf`, `GoReSym`, `Hercules`/`GnuCOBOL`, `VICE`, Dogbolt |
| [`ctf-mobile`](skills/ctf-mobile/SKILL.md) | `mobile` | Android APK/AAB/DEX/Smali/Manifest, JNI `.so`, Frida hooking, Flutter/React Native/Unity/Cordova/Xamarin, iOS IPA | `JADX`, `apktool`, `bundletool`, `MobSF`, `adb`/`scrcpy`, `Waydroid`, `Frida`, `objection`, `Blutter`/`reFlutter`, `libimobiledevice` |
| [`ctf-game-vm`](skills/ctf-game-vm/SKILL.md) | `game-vm` | Game Boy `.gb`/`.gbc` (SM83), GBA/NES/SNES/N64/NDS/Switch/PSX/PS2/PSP/Xbox/Arcade, saves, Unity/Godot/GameMaker/Flash, SPIR-V, VMs | `GhidraBoy`, `PyBoy`, `SameBoy`, `mGBA`, `BizHawk`, `Ryujinx`/`hactool`, `PCSX2`, `MAME`, `PKHeX`, `AssetRipper`, `Il2CppDumper`, `gdsdecomp`, `JPEXS` |
| [`ctf-pwn`](skills/ctf-pwn/SKILL.md) | `pwn` | Linux/Windows/macOS/kernel/V8 JS-engine mitigation, allocator/struct layout, libc parity, fuzzing & sanitizer triage | `readelf`, `pahole`, `checksec`, `pwntools`, `GDB`/`LLDB`, `how2heap`, `Valgrind`, `patchelf`/`pwninit`, `drgn`/`crash`, `d8`/`Turbolizer`, `AFL++`/`honggfuzz`/`KLEE`, `libc.rip` |
| [`ctf-web`](skills/ctf-web/SKILL.md) | `web` | Browser DevTools/HAR, proxies, route/param discovery, static AST audit, `ETag`/caches, CORS, injection (SQLi/SSTI/SSRF/XXE/deserialization), auth/JWT/OAuth, CSP and HTTP desync | `DevTools`, `curl`, `Burp`, `OWASP ZAP`, `Caido`, `mitmproxy`, `HTTP Toolkit`, `ffuf`, `feroxbuster`, `katana`, `gau`, `nuclei`, `Semgrep`/`CodeQL`, `Playwright` |
| [`ctf-api`](skills/ctf-api/SKILL.md) | `api` | REST/OpenAPI discovery & schema fuzzing, GraphQL, gRPC/Protobuf, WebSockets, JWT/OAuth2/OIDC/SAML + `jwt_inspect.py` | `curl`, `jq`, `Postman`/`Bruno`, `kiterunner`, `schemathesis`, `grpcurl`, `protoc`, `inql`, `clairvoyance`, `graphw00f`, `websocat`, `jwt_tool` |
| [`ctf-osint`](skills/ctf-osint/SKILL.md) | `osint` | Archives, RDAP/CT/BGP, passive intel, usernames/emails, reverse image, OSM/Sentinel/SunCalc geo, media/audio/ISBN & blockchain | `dig`, `whois`, `ExifTool`, `Sherlock`/`Maigret`/`Blackbird`, `Holehe`, `QGIS`, `Whisper`, `yt-dlp`, Wayback, Shodan/FOFA, Overpass, Sentinel Hub, OpenLibrary |
| [`ctf-malware`](skills/ctf-malware/SKILL.md) | `malware` | Safe static PE/ELF/macro/PDF/PowerShell triage, fuzzy hashing, sandboxes, defensive dump recovery & YARA/ClamAV rules | `ClamAV`, `diec`, `pefile`, `FLOSS`, `capa`, `oletools`/`XLMMacroDeobfuscator`/`pcodedmp`, `PSDecode`, `Speakeasy`/`Qiling`, `PE-sieve`, `CAPE`, `YARA` |
| [`ctf-misc`](skills/ctf-misc/SKILL.md) | `misc` | Multi-layer encodings, ISBN/check-digits, archives, fonts, MIDI, XML XPath, OCR/QR, esolangs, Z3/MiniZinc/PySAT + `decode_chain.py` | `CyberChef`, `ciphey`, `isbnlib`/`python-stdnum`, `fontTools`, `mido`, `ImHex`, `zbarimg`, `Tesseract`, `z3`/`MiniZinc`/`PySAT`/`clingo`, `tio.run` |
| [`ctf-ppc`](skills/ctf-ppc/SKILL.md) | `ppc` | Algorithmic & optimization contests under strict time/RAM caps: complexity bounds, graphs, DP, CP-SAT/LP, profiling | `PyPy3`, `g++`/`rustc`/`go`, `numpy`/`numba`, `sortedcontainers`, `networkx`/`igraph`, `OR-Tools`, `PuLP`/`cvxpy`, `hyperfine`/`py-spy` |
| [`ctf-science`](skills/ctf-science/SKILL.md) | `science` | Quantum circuits (`.qasm`), bioinformatics (FASTA/BAM/VCF), chemistry (SMILES/PDB), astronomy (FITS/ROOT), healthcare (DICOM/FHIR) | `Qiskit`/`Cirq`/`stim`, `Biopython`/`samtools`/`BLAST`, `RDKit`/`Open Babel`/`PyMOL`, `Astropy`/`DS9`/`uproot`, `pydicom`/`DCMTK`/`nibabel` |
| [`ctf-ai-ml`](skills/ctf-ai-ml/SKILL.md) | `ai-ml` | Safe `.safetensors`/ONNX/HDF5/GGUF/pickle/`.ipynb` inspection, interpretability, adversarial robustness & LLM/RAG guardrails | `PyTorch`/`ONNX Runtime`, `safetensors`, `fickling`, `modelscan`, `ART`/`TextAttack`, `SHAP`/`LIME`, `garak`/`pyrit`/`promptfoo`, `NeMo Guardrails`, Netron |
| [`ctf-blockchain`](skills/ctf-blockchain/SKILL.md) | `blockchain` | EVM/Solidity/Vyper storage & forks, bytecode, DeFi, Solana, Move, CosmWasm, NEAR, Substrate, TON, Cairo & Bitcoin | `Foundry`, `Hardhat`, `Slither`/`Aderyn`/`Halmos`/`hevm`/`Echidna`, `Heimdall-rs`, `solana-cli`/`Anchor`/`Bankrun`, `bitcoin-cli`/`bitcoinlib`, Dedaub, mempool.space |
| [`ctf-hardware`](skills/ctf-hardware/SKILL.md) | `hardware` | Embedded & UEFI/BIOS firmware, UART/SPI/I2C/JTAG, automotive CAN/UDS, RF/SDR & satellite IQ, NFC/EMV smart cards, FPGA & CPA | `unblob`, `UEFITool`/`chipsec`, `sigrok-cli`/`PulseView`, `can-utils`/`SavvyCAN`, `URH`/`GnuRadio`/`SatDump`, `Proxmark3`/`libnfc`/`Cardpeek`, `iverilog`/`yosys`/`nextpnr`, `ChipWhisperer` |
| [`ctf-cloud`](skills/ctf-cloud/SKILL.md) | `cloud` | Docker/OCI layer forensics, Kubernetes RBAC/manifests, AWS/Azure/GCP IAM & Terraform, Active Directory graph/ADCS audits | `docker`/`dive`/`skopeo`/`umoci`/`trivy`/`grype`/`syft`, `kubectl`/`kubeaudit`, `checkov`, `ScoutSuite`/`PMapper`/`AzureHound`, `BloodHound`/`Impacket`/`NetExec`/`Certipy` |
| [`ctf-jail`](skills/ctf-jail/SKILL.md) | `jail` | Pyjail/Bashjail/JS-jail escapes, seccomp & capability boundaries, GTFOBins/LOLBAS gadget lookups, AST source audits + `jail_static_matrix.py` | `seccomp-tools`, `python3 ast`, `strace`/`ltrace`, `GTFOBins`, `LOLBAS`, `capsh`/`getcap`, `bwrap`, `nsjail` |
| [`ctf-live`](skills/ctf-live/SKILL.md) | `live` | Live Attack-Defense & King-of-the-Hill SLA-first operations, telemetry, surgical patching & team board coordination | `CTFd`/`rCTF`/`FAUST`/`ENOWARS`, `Prometheus`/`Grafana`/`Loki`, `Suricata`/`Zeek`/`Wazuh`/`auditd`/`osquery`/`Velociraptor`, `Docker`/`git` |
| [`ctf-writeup`](skills/ctf-writeup/SKILL.md) | `writeup` | Structured 10-section writeups, SHA-256 chain of custody, second-path verification, verified-only flag ledger (`flag_ledger.py`), flag redaction & coordinated disclosure | `sha256sum`, `script`/`asciinema`, `git`, `pytest`/`bats`, writeup & redaction checklists |

---

## Authorized-Use & CTF Ethics Notice

All skills, references, and analytical scripts in `dsh-ctf-dabadaba-skills` are strictly for **authorized Capture The Flag competitions, isolated lab exercises, defensive code review, and security education**. Do not run active discovery or testing against systems without explicit authorization. See [SECURITY.md](SECURITY.md) for scope and reporting guidelines.

---

## Documentation

- [Tool Catalog (`400+` Tools)](docs/TOOL_CATALOG.md) — Complete 23-skill scenario-to-tool matrix (CTF Tooling Atlas, Kali Everything, Ehekatl, Windows/AD, niche, science & online tools) plus install recipes and base-image smoke test.
- [User Guide](docs/USER_GUIDE.md) — Installation, 23-category plugin configuration, and troubleshooting.
- [Architecture](docs/ARCHITECTURE.md) — Cordis lifecycle, rank precedence, and trust boundaries.
- [Authoring Guidelines](docs/GUIDELINES.md) — AAIF `SKILL.md` rules, token budgets, and script portability standards.
- [Audit Report](docs/AUDIT_REPORT.md) — Raw archive audit, 2026 web benchmarks, and compliance checklist.
- [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Security Policy](SECURITY.md) · [Third-Party Notices](THIRD_PARTY_NOTICES.md)
