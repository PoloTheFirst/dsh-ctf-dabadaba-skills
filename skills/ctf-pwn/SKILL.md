---
name: ctf-pwn
description: Audits native binaries for memory-safety root causes, evaluates compiler/runtime mitigations (PIE, NX, RELRO, Canary, seccomp), verifies libc/environment parity, and documents defensive fixes. Use after static logic is clear in authorized binary CTF labs.
license: MIT
compatibility: python3 >= 3.10, gdb (with pwndbg or gef), checksec, readelf, patchelf, seccomp-tools, pwninit.
metadata:
  category: pwn
  version: "1.1.0"
  upstream: "ljagiello/ctf-skills & Cristallin2006/DSH-CTF-Mode (MIT, rewritten)"
---

# CTF Binary Vulnerability Analysis & Mitigation Triage

Focus on deterministic root-cause identification, environment parity verification, and architectural security analysis for authorized binary CTF challenges. If the program's control flow is still unknown, start with `ctf-reverse`.

## Step 1 — Environment & Mitigation Inventory

Always verify the exact runtime contract before forming hypotheses:

```bash
file -b ./target
checksec --file=./target
ldd ./target
seccomp-tools dump ./target   # when seccomp filters are present
```

Record:
- **Architecture & ABI:** x86-64, AArch64, x86, ARM; static vs. dynamic linking.
- **Compiler mitigations:** Stack Canary, NX/DEP, PIE/ASLR, Partial vs. Full RELRO, CET/IBT.
- **Exact runtime libraries:** Challenge-supplied `libc.so.6` and `ld-linux` SHA-256 (`patchelf` / `pwninit` or challenge Dockerfile for local parity).

## Step 2 — Classify Root-Cause Vulnerability

Load [references/memory-classes-and-debugging.md](references/memory-classes-and-debugging.md) and confirm the exact bug class from source or disassembly:

| Category | Core Defect Pattern | Verification Check |
| :--- | :--- | :--- |
| **Stack / Buffer Bounds** | Unchecked read/copy length exceeding buffer allocation | Compare destination buffer size vs. maximum input length in disassembly |
| **Format String** | User-controlled input passed directly as format argument (`printf(buf)`) | Verify call-site registers/arguments in `objdump` or `gdb` |
| **Allocator / Lifetime** | Use-after-free, double-free, off-by-one chunk size, or integer overflow in `malloc` | Trace object lifecycle, free pointers, and glibc version allocator checks |
| **Type / Logic Bounds** | Signed-to-unsigned integer cast, negative array index, or TOCTOU check | Verify signedness of comparison instructions (`jl`/`jg` vs. `jb`/`ja`) |

## Step 3 — Controlled Diagnosis & Mitigation Verification

- Reproduce faults locally inside an isolated lab container using `gdb` (`bt`, `info proc mappings`, `vmmap`) to pinpoint the exact faulting instruction and corrupted invariant.
- Document the root cause, violated safety invariant, affected mitigation boundary, and clean remediation (bounds checks, explicit format specifiers, pointer nulling, Full RELRO + PIE + Canary).
- See [references/mitigations-and-triage.md](references/mitigations-and-triage.md) for environment parity and seccomp inspection commands.

## References

- [references/mitigations-and-triage.md](references/mitigations-and-triage.md) — `checksec` interpretation, libc parity, and seccomp audit workflow.
- [references/memory-classes-and-debugging.md](references/memory-classes-and-debugging.md) — GDB triage commands, crash attribution, and defensive hardening checks.
