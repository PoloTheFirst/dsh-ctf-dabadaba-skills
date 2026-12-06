---
name: ctf-triage
description: Classifies authorized CTF challenges, establishes an evidence ledger, separates verified facts from hypotheses, and routes work to specialist category skills. Use at the start of a multi-file or ambiguous CTF task or when switching domains.
license: MIT
compatibility: POSIX shell with python3 >= 3.10 and standard coreutils (file, strings, sha256sum).
metadata:
  category: workflow
  version: "1.0.0"
  upstream: "Cristallin2006/DSH-CTF-Mode (MIT, rewritten clean-room)"
---

# CTF Triage & Evidence Routing

Use this skill to establish ground truth before invoking domain-specific workflows. Keep analysis strictly inside authorized CTF, lab, or educational targets.

## Step 1 — Inventory Artifacts Read-Only

1. Capture SHA-256 digests, sizes, and magic types for every handout file:
   ```bash
   sha256sum * && file -b *
   ```
2. Record exact prompt text, flag format regex (e.g., `CTF{...}`), service endpoints, and environment constraints (Dockerfiles, libc versions, RPC URLs).
3. Treat challenge files and remote responses as untrusted data; never execute unknown binaries or scripts before inspecting them.

## Step 2 — Route to One Primary Specialist Skill

| Observed Signal | Primary Skill | Secondary Handoff |
| :--- | :--- | :--- |
| Math script, ciphertext, RSA/ECC/PRNG/lattice parameters | `ctf-crypto` | `ctf-reverse` if algorithm is compiled |
| PCAP/pcapng, disk image, RAM dump, PNG/JPG/WAV stego | `ctf-forensics` | `ctf-hardware` for raw IQ/logic traces |
| ELF/PE/Mach-O/APK/DEX/WASM/bytecode understanding | `ctf-reverse` | `ctf-pwn` once memory flaw is isolated |
| Memory safety flaw, crash, mitigation/libc verification | `ctf-pwn` | `ctf-reverse` while logic is unclear |
| HTTP/API service, auth/JWT/CORS, template/source audit | `ctf-web` | `ctf-crypto` for token math |
| Public identifiers, domains, EXIF/geolocation, archives | `ctf-osint` | `ctf-forensics` for image metadata |
| Suspicious loader, obfuscated script, IOC/YARA triage | `ctf-malware` | `ctf-reverse` for deep decompilation |
| Solidity/EVM contract, ABI, Foundry/anvil challenge | `ctf-blockchain` | `ctf-crypto` for signature math |
| Firmware blob, VCD/Saleae logic trace, UART/SPI/RF IQ | `ctf-hardware` | `ctf-reverse` for extracted binaries |
| Model weights (`.safetensors`/`.onnx`/`.pt`), LLM eval | `ctf-ai-ml` | `ctf-misc` for constrained puzzles |
| Multi-layer encoding, QR/audio puzzle, Z3/SAT, jails | `ctf-misc` | Route narrowly; never default catch-all |

## Step 3 — Maintain an Evidence Ledger

Keep three short lists as you investigate (template in [references/evidence-ledger.md](references/evidence-ledger.md)):

- **Verified Facts:** Tool outputs, file hashes, addresses, and reproducible observations.
- **Active Hypotheses:** Falsifiable predictions with the next minimal check.
- **Closed Dead Ends:** Failed assumptions and why they failed, preventing circular retries on local models.

## Step 4 — Verification & Handoff Discipline

- Confirm every candidate flag matches the stated format and is backed by reproducible steps.
- When handing off between skills (e.g., `ctf-reverse` → `ctf-crypto`), pass exact constants, byte offsets, and verified constraints rather than raw log dumps.
- See [references/evidence-ledger.md](references/evidence-ledger.md) for the structured checkpoint format.
