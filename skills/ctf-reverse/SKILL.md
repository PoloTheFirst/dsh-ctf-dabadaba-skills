---
name: ctf-reverse
description: MUST load before bash on an unknown binary or VM; bundles scripts/vm_recover.py (bytecode table, VM runner, opcode search). Reverses ELF/PE/Mach-O, Go/Rust/.NET/JVM/Python/WASM, packed executables, and retro 8-bit systems with Ghidra, IDA, Rizin, GDB, angr, and Qiling.
license: MIT
compatibility: python3 >= 3.10, ghidra (analyzeHeadless), radare2 or rizin, gdb, objdump, readelf, nm, strings, llvm-dwarfdump, z3-solver; optional binaryninja, hopper, retdec, cutter, lldb, frida, angr, unicorn, qiling, speakeasy, upx, diec, floss, capa, GoReSym, ilspycmd, pycdc, xdis, wabt, wine, GnuCOBOL, vice.
metadata:
  category: reverse
  version: "1.8.4-dev.1"
  upstream: "ljagiello/ctf-skills, Cristallin2006/DSH-CTF-Mode, Ehekatl & CTF Tooling Atlas (MIT)"
---

# CTF Reverse Engineering

Recover exact control flow, algorithms, constants, and validation logic from native, managed, obfuscated, packed, mainframe, or retro targets across Linux, Windows, and macOS. Route Android/iOS apps to `ctf-mobile` and modern game consoles/engines/custom VMs to `ctf-game-vm`.

**Start here.** The `skill` result prints `Base directory for this skill: <path>`; invoke the helper there in ONE bash call: `python3 "<base>/scripts/vm_recover.py" {table,run,search}` - e.g. `table --blob maze.bin --spec vm.json --limit 8`. Write a bespoke emulator only when no subcommand matches.

## Step 1 — Fast Binary, Symbol & Packer Triage

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
python3 scripts/binary_triage.py <binary>
file -b <binary>
diec <binary> 2>/dev/null || true
strings -a -t x -n 6 <binary> | head -n 60
strings -el -n 4 <binary> | head -n 40   # NativeAOT/.NET-AOT literals are UTF-16LE
nm -C <binary> 2>/dev/null || readelf -Ws <binary> | head -n 40
```

Handout-shape pre-checks:
- **Ciphertext with plaintext siblings:** a ciphertext shipped beside a same-size plaintext, or a filename equal to `sha256(plaintext)`, means compute `K = P xor C`, confirm one aperiodic keystream across every pair, then decrypt the ciphertext with no plaintext partner and mine its text/PDF/image content before any static RE of the binary.
- **Dead constant table:** a checked-in source table that disagrees with constants compiled into a patch, emulator, or binary is documentation, not input - trace the win-path call site, confirm which table it reads, and validate the inverted input against the shipped target instead of the table.
- **Data blob beside its producer:** a data file shipped with the not-stripped binary that emitted it means disassemble the writer first — `fwrite`/`serialize_*`/`dump*` symbols and its header-writing loop — and invert that serialization; a compression-looking extension is an unverified claim, not a detected format.

Check immediately:
- Format & OS target (`ELF`, Windows `PE32`/`PE32+`, `Mach-O`, `WASM`, `.pyc`, `.jar`, `.dll`, `.beam`, EBCDIC/COBOL, 6502/Z80).
- Debug symbols & layout (`llvm-dwarfdump --debug-line`, `pahole`, `size -A`, `PE-bear`/`CFF Explorer`/`pestudio`/`Dependencies`).
- Packer/compiler signature (`UPX`, PyInstaller `MEI`, Go `gopclntab`, Rust panic paths, .NET CLR, Delphi/VB6/AutoIt, OLLVM/MBA).
- NativeAOT/.NET-AOT marker (stripped ELF, no CLR header, ~170 stale `.dynsym` symbols): every literal is UTF-16LE, so the ASCII scan returns nothing - switch to `strings -el -n 4`, and expect each literal's final character to lack its high byte (truncation, not corruption); restore the tail before concluding no literal exists.

## Step 2 — Route by Reversing Scenario

| Scenario | Local & Online Tools | Reference Guide |
| :--- | :--- | :--- |
| Native ELF/PE/Mach-O disassembly, decompilation, MCP & binary diffing | `Ghidra` (`analyzeHeadless`/`pyghidra`/`GhidraMCP`/`ghidra-firmware-utils`), `IDA` (`ida-pro-mcp`/`LazyIDA`/`Keypatch`/`FindCrypt`/`flare-ida`), `Binary Ninja` (`binaryninja-mcp`), `Hopper`, `RetDec`/`Snowman`, `Radare2`/`Rizin`/`Cutter` (`r2ghidra`/`r2pipe`/`r2frida`), `ghidriff`, **Dogbolt** | [references/static-and-ghidra.md](references/static-and-ghidra.md) |
| Windows PE/.NET/Win32, Go, Rust, Swift, Python, JVM, WASM, Delphi/VB6/AutoIt | `wine`/`winedbg`, `qiling`, `speakeasy`, `PE-bear`/`CFF Explorer`/`Dependencies`, `ILSpy`/`dnSpyEx`/`dotPeek`/`dnlib`/`AsmResolver`/`NETReactorSlayer`/`de4dot`, `GoReSym`, `rustfilt`, `swift-demangle`, `pycdc`/`xdis`/`pycdas`/`PyLingual`, `CFR`/`Procyon`/`Fernflower`/`Recaf`/`Bytecode Viewer`, `WABT`, `IDR`/`DeDe`, `VB Decompiler`, `Exe2Aut` | [references/windows-and-managed-re.md](references/windows-and-managed-re.md) |
| NativeAOT / AOT-compiled .NET (stripped ELF, NOBITS `.hydrated`, stale `.dynsym`) vs a managed CLR assembly | `ILSpy`/`dnSpyEx`/`ilspycmd` read IL and metadata only, so a NativeAOT image gives them nothing - dump the hydrated strings from a gdb child | [references/static-and-ghidra.md](references/static-and-ghidra.md) |
| Dynamic tracing, unpacking, emulation, symbolic & constraint solving | `GDB` (`pwndbg`/`gef`), `LLDB`, `Frida`, `DynamoRIO`/`Intel Pin`, `strace`/`ltrace`, `UPX`, `FLOSS`, `capa`, `Unicorn`, `Qiling`, `angr`, `Triton`, `z3`/`cvc5` | [references/dynamic-and-unpacking.md](references/dynamic-and-unpacking.md) |
| SROP (execute-only code page, NX stack, no writable mapping) | `rt_sigframe`/`sigcontext` offsets, `sigreturn` frame construction, byte-verified `0f 05` gadgets, one-syscall `write` oracle | [references/srop-x86_64.md](references/srop-x86_64.md) |
| Mainframe (IBM Z / COBOL / EBCDIC) & retro 8-bit/16-bit platforms | `Hercules`/`z390`/`TK4-`, `GnuCOBOL`, `x3270`/`Zowe`, `VICE` (C64), `DOSBox`/`86Box`, `Hatari`, `FS-UAE`, `SimH`, `ACME`/`ca65`/`da65`/`z80dasm` | [references/mainframe-and-retro-8bit.md](references/mainframe-and-retro-8bit.md) |

- Win path prints the flag itself: take the printed body verbatim but test the documented challenge format prefix (case may differ) — a binary printing `Flag{...}` can be a lowercase `flag{...}` challenge.

## Step 3 — Verification Rules

- Compare decompiler pseudocode against actual assembly (`objdump -d -M intel` or P-code) whenever integer width, signedness, or SIMD operations appear.
- Validate inverted inputs directly against the unmodified target (or via `wine` / `qemu-user` / retro emulator for cross-OS/cross-arch binaries).

## Checkpoint discipline
- Run `scripts/vm_recover.py` before writing a bespoke VM emulator: `table` decodes an opcode table, `run` executes a bounded trace, `search` BFS-searches the accepted input.
- Persist the recovered opcode map, accepted input and byte offsets to `out/` as soon as they verify, then extend from that file instead of re-tracing.

## References & Helpers

- [references/static-and-ghidra.md](references/static-and-ghidra.md) — Ghidra/IDA/Binja/Hopper/RetDec, MCP/plugins, `r2ghidra`/`r2frida`, `ghidriff`, and crypto-constant spotting.
- [references/windows-and-managed-re.md](references/windows-and-managed-re.md) — Windows PE (`wine`/`qiling`/`speakeasy`/`PE-bear`), .NET, Go, Rust, Swift, Python (`xdis`/`PyLingual`), JVM (`Recaf`/`Procyon`), WASM, BEAM, Delphi/VB6/AutoIt.
- [references/dynamic-and-unpacking.md](references/dynamic-and-unpacking.md) — `GDB`/`LLDB`/`Frida`/`DynamoRIO`, unpacking (`UPX`/`Qiling`), `FLOSS`/`capa`, `angr`/`Triton`, and `z3` solving.
- [references/srop-x86_64.md](references/srop-x86_64.md) — `rt_sigframe`/`sigcontext` offsets, the `rsp-8` frame convention, the `read`-count syscall-number trick, and a one-syscall `write` frame oracle.
- [references/mainframe-and-retro-8bit.md](references/mainframe-and-retro-8bit.md) — IBM Mainframe/COBOL/EBCDIC (`Hercules`/`GnuCOBOL`/`x3270`) and 8-bit/16-bit retro platforms (`VICE`/`DOSBox`/`Hatari`/`SimH`/`ca65`/`z80dasm`).
- [references/anti-analysis-and-vm.md](references/anti-analysis-and-vm.md) — anti-debug and anti-VM checks, packer unpacking, VM dispatch recovery with `vm_recover.py`, and Go/Rust/.NET/WASM runtime signatures.
- [scripts/binary_triage.py](scripts/binary_triage.py) — Zero-dependency Python 3 ELF/PE/Mach-O/WASM/DEX header, mitigation, and entropy inspector.
- [scripts/vm_recover.py](scripts/vm_recover.py) — Zero-dependency Python 3 opcode-table decoder, bounded emulator, and BFS input search for custom VMs: `python3 scripts/vm_recover.py table --blob vm.bin --spec vm.json --limit 16`.
