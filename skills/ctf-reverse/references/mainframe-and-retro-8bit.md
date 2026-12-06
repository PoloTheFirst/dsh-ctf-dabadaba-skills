# Mainframe, COBOL & Retro 8-Bit/16-Bit Reversing Reference

## 1. Mainframe & Enterprise Systems (IBM Z / COBOL / EBCDIC)

- **Emulation & toolchains:** `Hercules` / `z390` / `TK4-` (System/370–z/Architecture emulation), `GnuCOBOL` (`cobc -x prog.cob` to compile/test COBOL locally), `x3270` / `c3270` / `wc3270` (TN3270 terminal access), and `Zowe` (modern dataset/CLI tooling).
- **Encoding pitfall (EBCDIC vs. ASCII):** Mainframe datasets and tape dumps often use **EBCDIC** (`cp037` or `cp500`) instead of ASCII! Test conversion cleanly in Python before concluding a blob is encrypted:
  ```python
  raw = open("dataset.bin", "rb").read()
  print(raw.decode("cp037", errors="replace")[:400])
  ```
- **Common mainframe artifacts:** Fixed-width 80-column card images (no newlines!), JCL (`//JOB`, `//EXEC`, `//DD`), REXX scripts, COBOL `COMP-3` packed decimal (`BCD` nibbles with sign nibble `C`/`D`/`F`), VSAM datasets, and CICS/IMS/DB2 transaction logs.

## 2. Retro Computing & 8-Bit/16-Bit Platforms

| Platform / Architecture | Emulators & Monitors | Assemblers & Disassemblers |
| :--- | :--- | :--- |
| **Commodore 64 / VIC-20 / PET (6502/6510)** | `VICE` (built-in interactive monitor) | `ACME`, `KickAssembler`, `ca65`, `da65`, Ghidra `6502` |
| **MS-DOS / 16-bit x86 (`.com`, `.exe` MZ)** | `DOSBox` (debug build), `PCem`, `86Box` | `NASM`, `objdump -m i8086`, Ghidra `x86:LE:16:Real`, `radare2 -b 16` |
| **Atari ST / Amiga (Motorola 68000)** | `Hatari`, `FS-UAE`, `WinUAE` | Ghidra `68000`, `radare2 -a m68k` |
| **Apple II / BBC Micro / Atari 8-bit (6502)** | `AppleWin`, `BeebEm`, `Altirra`, `MAME` | `ca65`, `da65`, `MAME` debugger |
| **Z80 / CP/M / ZX Spectrum** | `MAME`, `Fuse` | `z80asm`, `sjasmplus`, `z80dasm`, `radare2 -a z80` |
| **Historical Minicomputers (PDP-11, VAX)** | `SimH` | Architecture-specific `objdump` / Ghidra SLEIGH |

## 3. Retro Reversing Workflow

1. **Identify container/header first:** `.prg` (2-byte little-endian load address on C64), `.com` (raw flat binary loaded at `0x0100` in DOS), `MZ` header (16-bit DOS `.exe`), `.d64`/`.adf`/`.img` floppy disk images.
2. **Emulate before full static reversing:** Stepping through a password check in `VICE` monitor, `DOSBox` debugger, or `MAME` debugger is usually far faster than manually resolving bank-switched memory maps.
3. **Check digital-logic / toy CPU files:** If a challenge ships `.circ` (Logisim) or `.dig` (Digital) circuit files, inspect them in `Logisim` / `Digital` or export to Verilog for simulation (`Verilator` / `iverilog` in `ctf-hardware`).
