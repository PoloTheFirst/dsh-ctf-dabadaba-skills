---
name: ctf-reverse
description: Analyzes compiled executables, packed binaries, bytecode, WebAssembly, firmware images, and Android APKs using static decompilation, dynamic tracing, and constraint solving. Use when understanding program logic, algorithms, or validation checks is the primary task.
license: MIT
compatibility: python3 >= 3.10, ghidra (analyzeHeadless), radare2 or rizin, gdb, objdump, readelf, jadx, apktool, wasm2wat, z3-solver.
metadata:
  category: reverse
  version: "1.0.0"
  upstream: "ljagiello/ctf-skills & Cristallin2006/DSH-CTF-Mode (MIT, rewritten)"
---

# CTF Reverse Engineering

Recover exact control flow, data transformations, constants, and validation predicates from compiled or obfuscated targets. Once a memory-safety flaw is isolated and mitigation analysis is needed, transition to `ctf-pwn`.

## Step 1 — Fast Structural Triage

Run the bundled Python 3 inspector first before opening a heavy decompiler:

```bash
python3 scripts/binary_triage.py <binary>
```

Check immediately:
- Format & ISA (`ELF`, `PE`, `Mach-O`, `DEX`, `WASM`, `.pyc`, `.jar`, `.beam`).
- Linking & stripping (`file`, `readelf -S`, `nm -C`, `strings -n 6`).
- Packer / encryption evidence (high section entropy `>7.2`, abnormal section names such as `UPX0`/`UPX1`, minimal import table).
- Language runtime indicators (Go `gopclntab`, Rust panic strings, .NET CLR metadata, PyInstaller `MEI`, Electron ASAR).

## Step 2 — Choose Analysis Track

1. **Static Analysis & Headless Ghidra** → Load [references/static-and-ghidra.md](references/static-and-ghidra.md)
   - Locate `main`/entry points, cross-reference success/failure strings, rename recovered variables, and verify decompiler type widths against assembly/P-code.
2. **Dynamic Tracing, Unpacking & Symbolic Solving** → Load [references/dynamic-and-unpacking.md](references/dynamic-and-unpacking.md)
   - Observe baseline I/O inside an isolated environment (`ltrace`, `strace`, `gdb`), verify unpacked memory images by SHA-256/header sanity, and model pure algebraic checks with `z3`.
3. **Android APK, Bytecode & WASM** → Load [references/android-and-bytecode.md](references/android-and-bytecode.md)
   - Decompile DEX with `jadx`, inspect `AndroidManifest.xml`, isolate JNI native `.so` boundaries, disassemble `.pyc`/`wasm` cleanly.

## Step 3 — Verification Discipline

- Never trust decompiler output blindly when integer signedness, struct alignment, or SIMD instructions appear; confirm critical loops in disassembly (`objdump -d -M intel`).
- Cross-check any mathematically inverted input directly against the unmodified binary or a verified oracle harness.

## References & Helpers

- [references/static-and-ghidra.md](references/static-and-ghidra.md) — Headless Ghidra, `radare2`/`rizin`, Go/Rust symbol recovery, and decompiler caveats.
- [references/dynamic-and-unpacking.md](references/dynamic-and-unpacking.md) — Safe baseline tracing, unpacking verification, and `z3` modeling.
- [references/android-and-bytecode.md](references/android-and-bytecode.md) — APK/DEX/JNI, Python bytecode, JVM, and WASM reversing workflows.
- [scripts/binary_triage.py](scripts/binary_triage.py) — Zero-dependency Python 3 ELF/PE/Mach-O/WASM/DEX header and entropy inspector.
