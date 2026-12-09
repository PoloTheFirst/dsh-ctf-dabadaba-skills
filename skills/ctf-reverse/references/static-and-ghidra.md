# Static Analysis & Headless Ghidra

## CLI Baseline (`binutils` & `radare2`)

```bash
readelf -h -S -l <elf>
objdump -d -M intel --disassemble=main <elf>
r2 -q -c "aaa; afl; pdf @ main" <binary>
```

## Headless Ghidra Workflow

Use Ghidra's built-in `analyzeHeadless` for reproducible batch analysis without third-party RPC daemons:

```bash
analyzeHeadless /tmp/ghidra_proj ctf_proj -import <binary> -postScript ExportDecompiled.py -deleteProject
```

## Decompiler Verification Rules

1. **Integer width & signedness:** Confirm 32-bit vs. 64-bit truncations and `sar` vs. `shr` directly in assembly when checking crypto/hash loops.
2. **Crypto constant spotting:** Search `.rodata` for standard S-boxes (`0x63, 0x7c, 0x77, 0x7b` for AES), SHA-256 IVs (`0x6a09e667`), ChaCha20 `"expand 32-byte k"`, or CRC32 polynomials (`0xedb88320`).
3. **Go & Rust binaries:** Inspect `.gopclntab` function tables (`go tool objdump`) and demangle Rust symbols (`rustfilt` / `c++filt`).

## Extended Decompilers, Loaders & Scripting Bridges (Atlas)

- **Additional decompilers:** `Hopper` (friendly macOS/Linux/ARM UI), `RetDec` and `Snowman` (open-source second-opinion decompilers).
- **MCP & automation bridges:** `GhidraMCP`, `ida-pro-mcp`, `binaryninja-mcp`, `r2pipe`, `r2frida`, `r2ghidra`, `r2dec`, `ghidra-firmware-utils`.
- **Productivity plugins:** `LazyIDA`, `Keypatch`, `FindCrypt`, `HexRaysPyTools`, and `flare-ida` (malware/crypto/string helpers).

## Constructor-Initialized Payload Tables

- **Absent from strings, built at load:** disassemble every `.init_array` constructor and treat its RIP-relative `.rodata` reads as a payload table before trusting decompiler output.
- Trap: trusting Ghidra pseudocode for a constructor that appears only as an `.init_array` registration.
- Fallback: walk `.init_array`, resolve each entry, follow `lea`/`movabs` operands into `.rodata`, and rebuild the table by index.
- Verify: the reconstructed indices form a permutation of `0..n-1` and the assembled bytes decode to a printable flag.

## Stack-Immediate Payload Tables

- **Absent from `strings`, built on the stack:** a payload materialised by consecutive `mov BYTE PTR [rbp-disp], imm8` stores (`c6 85 <disp32> <imm8>` or `c6 45 <disp8> <imm8>`) never lands in `.rodata`.
- Dump every such store in dispatch order, take the key from the `mov esi,0xffffffNN` that feeds the sibling xor loop, XOR each immediate with it, and read the string.
- A long run of stack byte-immediates feeding one `strcmp` is a complete offline payout for the Step 0 reachability gate.
