---
name: ctf-pwn
description: MUST load before bash on an ELF/PE service or a crash; bundles scripts/pwn_scaffold.py (cyclic offsets, leak classifier, ROP chain emitter). Audits memory-safety root causes, PIE/NX/RELRO/Canary/seccomp mitigations, libc parity, heap layouts, and fuzzing triage with checksec, pwndbg, and pwntools.
license: MIT
compatibility: python3 >= 3.10, gdb (pwndbg or gef), lldb, valgrind, readelf, size, pahole, checksec, patchelf, seccomp-tools; optional pwntools, pwninit, glibc-all-in-one, ROPgadget, ropper, rp++, one_gadget, qemu-system, drgn, crash, d8, afl++, honggfuzz, boofuzz, radamsa, klee, rr, wine.
metadata:
  category: pwn
  version: "1.8.4-dev.1"
  upstream: "ljagiello/ctf-skills, Cristallin2006/DSH-CTF-Mode, Ehekatl & CTF Tooling Atlas (MIT)"
---

# CTF Binary Vulnerability Analysis & Mitigation Triage

Conduct deterministic binary layout inspection, memory-safety root-cause analysis, runtime parity checks, and defensive verification on authorized Linux, Windows, macOS, kernel, and JS-engine CTF targets. If program semantics are still unknown, inspect statically with `ctf-reverse` first.

**Start here.** The `skill` result prints `Base directory for this skill: <path>`; invoke the helper there in ONE bash call: `python3 "<base>/scripts/pwn_scaffold.py" {offset,pack,leaks,chain}` - e.g. `offset --length 64 --find 0x61616161 --size 8`. Re-implement only when no subcommand matches.

## Step 1 — Binary Layout, Structs & Mitigation Inventory

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
file -b ./target
readelf -h -l ./target 2>/dev/null || otool -l ./target 2>/dev/null || true
size -A ./target 2>/dev/null || true
checksec --file=./target        # or: pwn checksec ./target
seccomp-tools dump ./target 2>/dev/null || true
pahole ./target 2>/dev/null || true
```

A handout copied out of an archive loses the exec bit: `chmod 755 ./target` before running it.

Record:
- **Architecture & OS:** x86-64, AArch64, ARM, MIPS, RISC-V; Linux ELF, Windows PE (`ASLR`/`DEP`/`CFG`/`CET`), or macOS Mach-O (`otool`/`codesign`/`jtool2` hardened runtime & entitlements).
- **Mitigations & Runtime Parity:** Stack Canary, NX/DEP, PIE/ASLR, Partial/Full RELRO, seccomp BPF, exact `Dockerfile`/`libc.so.6`/`ld-linux` or `musl` version (`patchelf`/`pwninit`).

## Step 2 — Route by Binary Analysis Scenario

| Scenario | Local & Online Tools | Reference Guide |
| :--- | :--- | :--- |
| Mitigations, libc/loader parity, seccomp filters, gadget inventory | `checksec`, `patchelf`, `pwninit`, `glibc-all-in-one`, `seccomp-tools`, `ROPgadget`, `ropper`, `rp++`, `one_gadget`, **`libc.rip`** | [references/mitigations-and-triage.md](references/mitigations-and-triage.md) |
| Stack, heap, format-string & integer root causes, allocators & sanitizers | `GDB` (`pwndbg`/`gef`), `LLDB`, `how2heap` (reference), `heap-viewer`/`villoc`, `Valgrind`, `ASan`/`UBSan`/`MSan`/`TSan`, `rr`, `pahole`, `strace`/`ltrace` | [references/memory-classes-and-debugging.md](references/memory-classes-and-debugging.md) |
| Attacker-supplied function pointer (`scanf("%lx")` -> `call rax`), computed jump to a win function | `objdump -d`, `readelf -p .rodata`, `ROPgadget` | [references/memory-classes-and-debugging.md](references/memory-classes-and-debugging.md) |
| Data-only byte-write primitive (VM opcode stores an arbitrary byte) staging a command string, then partial overwrite of a RESOLVED GOT entry to a same-page libc function (`puts` -> `popen`) | `objdump -d`, `readelf -r`, GOT/PLT math | [references/memory-classes-and-debugging.md](references/memory-classes-and-debugging.md) |
| AArch64 bare-metal ELF under `qemu-system-aarch64 -kernel` (MMU on, no OS, serial console) | `aarch64-linux-gnu-objdump`, `gdb-multiarch`, hand page-table walk | [references/memory-classes-and-debugging.md](references/memory-classes-and-debugging.md) |
| Kernel modules, JS engines (V8/JSC), macOS Mach-O, Windows PE & fuzzing harnesses | `qemu-system`, `extract-vmlinux`, `drgn`/`crash`, `KASAN`/`KCSAN`, `syzkaller`, `d8` (`--trace-turbo`/`Turbolizer`), `Fuzzilli`/`Domato`, `otool`/`codesign`/`jtool2`/`class-dump`, `AFL++`/`libFuzzer`/`honggfuzz`/`boofuzz`/`radamsa`/`atheris`/`cargo-fuzz`/`go-fuzz`/`Jazzer`/`KLEE`/`S2E`, `x64dbg`/`WinDbg`/`TTD`/`wine` | [references/kernel-fuzzing-and-windows.md](references/kernel-fuzzing-and-windows.md) |

Win-path filename gate: resolve each win function's literal filename from `.rodata` and require it in both the handout and the declared runtime image before any exploit work; absent -> `insufficient_handout` with the `.rodata` offset.

## Step 3 — Verification & Hardening Discipline

- Verify the exact violated invariant (bounds, object lifetime, allocator metadata, JIT type assumption, or race window) inside a reproducible local debugger session.
- Document the exact defensive remediation (`-fstack-protector-strong`, `-D_FORTIFY_SOURCE=2`, `-fPIE -pie`, `-Wl,-z,relro,-z,now`, bounds/lifetime checks, constant format strings).
- **Interactive oracle pacing:** on a remote leak, prefix, or timing oracle set TCP_NODELAY, measure one round's wall time before launching N rounds, and prefer an adaptive/binary search over byte-at-a-time probing. A 256-step byte loop over a delayed-ACK link costs roughly a minute and can consume the whole budget; run long loops in the background behind a printed progress counter.

## Checkpoint discipline
- Use `scripts/pwn_scaffold.py` for cyclic offsets, packing and ROP chain layout before re-implementing them: `offset`, `pack`, `leaks` and `chain`.
- Persist the working exploit plus verified primitives (offset, leak, gadget, libc base) to `out/` at roughly half the budget, then iterate from that file.

## References

- [references/mitigations-and-triage.md](references/mitigations-and-triage.md) — `checksec`, `patchelf`/`pwninit`, glibc/musl version parity, `rp++`/`ROPgadget`, `libc.rip`, and `seccomp-tools`.
- [references/memory-classes-and-debugging.md](references/memory-classes-and-debugging.md) — `GDB`/`LLDB`, `how2heap`/`heap-viewer`/`villoc`, `Valgrind`, `ASan`/`UBSan`, `pahole`, and crash attribution.
- [references/kernel-fuzzing-and-windows.md](references/kernel-fuzzing-and-windows.md) — Kernel (`QEMU`/`drgn`/`crash`/`syzkaller`), Browser JS engines (`d8`/`Turbolizer`), macOS Mach-O (`otool`/`jtool2`), multi-language fuzzing (`AFL++`/`honggfuzz`/`boofuzz`/`KLEE`), and Windows (`x64dbg`/`WinDbg`/`TTD`).
- [references/heap-and-format-string.md](references/heap-and-format-string.md) — glibc heap layout across 2.26-2.34, tcache/fastbin/unsorted primitives, FSOP, format-string reads and writes, ret2csu/dlresolve, seccomp ORW.
- [scripts/pwn_scaffold.py](scripts/pwn_scaffold.py) — Offline Python 3 cyclic offset, u32/u64 pack/unpack, leak classifier, and ROP chain builder: `python3 scripts/pwn_scaffold.py offset --length 256 --find 0x61616161 --size 8`.
