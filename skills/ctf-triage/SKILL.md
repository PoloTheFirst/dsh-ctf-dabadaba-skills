---
name: ctf-triage
description: MUST load before bash on any CTF challenge whose category is not yet proven; it routes to the right specialist skill. Performs read-only hash/format/archive/diff intake, runs capability probes, keeps an evidence ledger, and links offline and online toolchains.
license: MIT
compatibility: POSIX shell with python3 >= 3.10, file, strings, sha256sum, 7z, tar, diff, xxd; optional TrID, Kaitai Struct, fq, ImHex, jq, binwalk, unblob, cabextract, innoextract.
metadata:
  category: workflow
  version: "1.8.4-dev.1"
  upstream: "Cristallin2006/DSH-CTF-Mode, Ehekatl CTF Tools & CTF Tooling Atlas (MIT)"
---

# CTF Triage, Intake & 22-Skill Routing

Establish ground truth read-only before launching heavyweight domain tools. Operate strictly within authorized CTF competitions, lab ranges, or educational exercises, and never execute untrusted challenge artifacts directly on your host.

**Step 0 - Handout reachability gate:** Run [references/handout-reachability-gate.md](references/handout-reachability-gate.md) before any tool call to decide whether the flag can exist offline and to record the verdict first.

**Step 0 deadline:** reach that verdict within the first two tool calls (inventory plus one payout-reachability check). A payout that is absent, redacted, remote-only, or a documented placeholder is a recorded `insufficient_handout` report, not a scavenger hunt - do not spend the turn budget looking for a flag the handout does not contain.

**Never submit a remembered flag literal:** if a candidate matches a known public flag, a template, or a prior writeup and was not read from the live target or oracle output, keep probing the live service - a rotated canary only accepts bytes the target itself minted.

## Step 1 — First-15-Minutes Read-Only Intake & Capability Probe

```bash
sha256sum * && file -b *
7z l archive.zip 2>/dev/null || tar -tzf archive.tar.gz 2>/dev/null || true
for t in file strings xxd binwalk unblob exiftool jq tshark gdb; do command -v "$t" >/dev/null && echo "ok:$t" || echo "miss:$t"; done
```

Record immediately:
- Exact prompt text, flag regex (`CTF{...}`), rules of engagement, remote host/port/URL/RPC, and supplied `Dockerfile`/libc/runtime versions.
- Archive inventories before extracting (`7z l`, `tar -tzf`, `cabextract`/`innoextract`), raw byte headers (`xxd -l 64`, `ImHex`, `TrID`, `Kaitai Struct`, `fq`, `Hachoir`/`Construct`), and diffs (`diff -u`) when paired files exist.
- Work strictly on copies inside a disposable container or VM with no personal credentials mounted.

## Step 2 — Route to One Primary Specialist Skill (22-Skill Matrix)

| Observed Signal / Artifact | Primary Skill | Common Handoff |
| :--- | :--- | :--- |
| Ciphertext, hashes/KDF, OpenSSL cert, RSA/ECC/lattice/ZKP/PQC/PRNG | `ctf-crypto` | `ctf-reverse` |
| Disk image, RAM dump, SQLite DB, EVTX/Registry/MFT, PDF/Office/G-code | `ctf-forensics` | `ctf-stego` / `ctf-network` |
| `.pcap`/`.pcapng`, DNS/ICMP tunnel, TLS/WPA, USB/BLE, Modbus/S7/ICS | `ctf-network` | `ctf-forensics` / `ctf-crypto` |
| PNG/JPEG/BMP/GIF/WAV/FLAC/MP4 hidden data, spectrogram, Unicode, QR | `ctf-stego` | `ctf-misc` / `ctf-forensics` |
| ELF/PE/Mach-O/WASM/Go/Rust/.NET/Python bytecode, mainframe, retro 8-bit | `ctf-reverse` | `ctf-pwn` / `ctf-malware` |
| Android `.apk`/`.aab`/`.dex`, JNI `.so`, iOS `.ipa`, Flutter/React Native | `ctf-mobile` | `ctf-reverse` / `ctf-game-vm` |
| Game Boy `.gb`/`.gbc`, GBA/NES/SNES/N64/NDS/PSX/Switch, Unity/Godot/VM | `ctf-game-vm` | `ctf-reverse` |
| Memory safety flaw, crash, glibc/kernel/V8/Windows/macOS mitigation/fuzz | `ctf-pwn` | `ctf-reverse` |
| Web app, HTML/DOM, DevTools/HAR, cookies, proxy, source audit, server flaws | `ctf-web` | `ctf-api` / `ctf-crypto` |
| REST/OpenAPI, GraphQL, gRPC/Protobuf, WebSockets, JWT/OAuth2/SAML | `ctf-api` | `ctf-web` / `ctf-crypto` |
| Handles, domains, Wayback, RDAP, EXIF, OSM/SunCalc geo, media/ISBN lookup | `ctf-osint` | `ctf-stego` / `ctf-misc` |
| Suspicious PE/ELF/macro/script sample, IOCs, YARA, CAPA, sandbox triage | `ctf-malware` | `ctf-reverse` / `ctf-network` |
| Solidity/EVM/Solana/Move/CosmWasm/Bitcoin contract, RPC, storage trace | `ctf-blockchain` | `ctf-crypto` |
| Firmware, UEFI/BIOS, logic bus, RF/SDR, CAN automotive, NFC/RFID, satellites | `ctf-hardware` | `ctf-reverse` |
| Docker/OCI, Kubernetes/RBAC, AWS/Azure/GCP IAM, IaC, Active Directory | `ctf-cloud` | `ctf-web` / `ctf-forensics` |
| `.safetensors`/`.onnx`/`.pt`/`.gguf`, `.ipynb`, adversarial ML, LLM agents | `ctf-ai-ml` | `ctf-misc` |
| Algorithmic task, strict time/RAM bounds, graph/DP/CP-SAT/LP optimization | `ctf-ppc` | `ctf-crypto` / `ctf-misc` |
| `.qasm` quantum, FASTA/BAM/VCF bio, SMILES/PDB chem, FITS/ROOT, DICOM | `ctf-science` | `ctf-misc` / `ctf-forensics` |
| Live Attack-Defense / KotH services, SLA monitoring, surgical patching | `ctf-live` | `ctf-network` / `ctf-web` |
| Encodings, ISBN/check-digits, fonts, MIDI, esolangs, Z3/MiniZinc | `ctf-misc` | Use narrowly; never catch-all |
| Pyjail/Bashjail/JS-jail, restricted interpreter, seccomp & sandbox escape boundaries | `ctf-jail` | `ctf-pwn` when a native bug is the escape |
| Reproducible writeup, SHA-256 ledger, second-path check, flag redaction | `ctf-writeup` | Use at solve handoff |

## Step 3 — Evidence Ledger, Safety & Online Tool Discipline

- Maintain **Verified Facts**, **Active Hypotheses**, and **Closed Dead Ends** via [references/evidence-ledger.md](references/evidence-ledger.md).
- Consult [references/artifact-selection-matrix.md](references/artifact-selection-matrix.md) for unknown file extensions, 15-minute triage pacing, and containment/flag rules.
- For browser-based CTF tools (CyberChef, dCode, Aperi'Solve, Dogbolt, PacketTotal, etc.), check [references/online-tools-index.md](references/online-tools-index.md) and **never upload private credentials or non-CTF data** to third-party services.

## Step 4 — Time Budget, Stuck Threshold & Endgame

- **Stuck threshold (30–45 min):** when a challenge yields no new verified fact for 30 minutes, make one deliberate
  escalation (a different tool, a different specialist skill, or a hint when the event prices it favourably); at 45
  minutes park it with its blockers and tried paths written down. Parking is a decision — not silent abandonment and
  not a blind retry.
- **Submit only verified flags:** record every candidate in `ctf-writeup`'s `scripts/flag_ledger.py` before
  submitting, and submit only what carries evidence (platform echo or local checker output). A remembered,
  duplicated or guessed literal never reaches the platform.
- **Endgame (last 15–20 % of the clock):** reconcile unsubmitted verified flags first, take the cheap remaining
  challenges, open no new hard challenge, and keep live-service patches stable. A verified flag that never reached
  the scoreboard scores nothing.

## References

- [references/artifact-selection-matrix.md](references/artifact-selection-matrix.md) — Artifact-to-tool routing matrix, first-15-minutes triage flow, and containment/authorization policy.
- [references/evidence-ledger.md](references/evidence-ledger.md) — Structured checkpoint template and context-hygiene rules.
- [references/online-tools-index.md](references/online-tools-index.md) — Curated online web CTF tools across all domains with privacy boundaries.
- [references/handout-reachability-gate.md](references/handout-reachability-gate.md) — Step 0 gate: handout inventory, question attachment, payout reachability, external-artifact and media checks, and the four-verdict table.
- [references/tool-less-host-fallbacks.md](references/tool-less-host-fallbacks.md) — Host capability sweep and stdlib-only replacements for absent binaries: pcap/pcapng, ELF decode, image containers, archive walks.
- [references/elf-and-disassembly-fallbacks.md](references/elf-and-disassembly-fallbacks.md) — Stdlib ELF section/symtab walker, STT_TLS and .tdata constant rules, and a tested x86-32/64 instruction-length decoder.
