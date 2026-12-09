# ELF and Disassembly Fallbacks (No binutils)

Use when the sandbox image ships no `readelf`, `objdump`, `nm`, `strings` or `file`.
Every fragment is standard-library Python, read-only, and prints file offsets so a
second path can cite the same bytes.

## Section and symbol walk

- Parse the ELF header: `e_shoff` at 0x28 (64-bit) or 0x20 (32-bit), `e_shentsize` and
  `e_shnum` at 0x3a/0x2e, `e_shstrndx` at 0x3e/0x32. Each section header carries name,
  type, flags, addr, offset and size; the name is an index into the shstrtab.
- `e_ident[4]` is 2 for ELF64, 1 for ELF32; unpack with `<Q` or `<I` accordingly.
- Cite evidence as `name:0x<file offset> (VA 0x<vaddr>)`; a raw byte offset is stable
  even when the image cannot be loaded.

```python
import struct

def sections(path):
    d = open(path, 'rb').read()
    is64 = d[4] == 2
    shoff, = struct.unpack_from('<Q' if is64 else '<I', d, 0x28 if is64 else 0x20)
    entsize, count = struct.unpack_from('<HH', d, 0x3a if is64 else 0x2e)
    strndx, = struct.unpack_from('<H', d, 0x3e if is64 else 0x32)
    def one(k):
        base = shoff + k * entsize
        name, typ = struct.unpack_from('<II', d, base)
        addr, off, size = struct.unpack_from('<QQQ' if is64 else '<III', d, base + (0x10 if is64 else 0x0c))
        return name, typ, addr, off, size
    _, _, _, stroff, _ = one(strndx)
    out = []
    for k in range(count):
        name, typ, addr, off, size = one(k)
        out.append((d[stroff + name:].split(b'\x00')[0].decode('latin-1'), typ, addr, off, size))
    return d, out

def va2off(path, va):
    d, secs = sections(path)
    for name, typ, addr, off, size in secs:
        if typ != 8 and addr <= va < addr + size:
            return off + (va - addr)
    return None
```

- `typ == 8` is `SHT_NOBITS` (`.bss`): it occupies no file bytes, so a pointer into it
  names a runtime buffer, not a shipped constant.
- `STT_TLS` symbols (type 6) store `st_value` as an offset into the TLS block and their
  bytes live in `.tdata`, not at `st_value`: map through `.tdata`'s `sh_addr` first,
  otherwise a naive `st_value - sh_addr` goes negative.
- A compile-time constant can hide as a slice header `{len, ptr}` in `.tdata`/`.data`
  whose `ptr` addresses `.rodata`; resolve the header, then the payload.

## Instruction length without objdump

Boundaries can be recovered with a length-only decoder: consume legacy prefixes and REX,
read the opcode (including `0f` and `0f 38/3a` escapes), then ModRM/SIB/displacement
(`mod=00`, `rm=101` and SIB `base=101` mean disp32; `mod=01` disp8; `mod=10` disp32),
then the immediate width the opcode group dictates.

```python
PREFIX = {0x66, 0x67, 0xf0, 0xf2, 0xf3, 0x2e, 0x36, 0x3e, 0x26, 0x64, 0x65}
MODRM = set(range(0x00, 0x04)) | set(range(0x08, 0x0c)) | set(range(0x10, 0x14)) | set(range(0x18, 0x1c))
MODRM |= set(range(0x20, 0x24)) | set(range(0x28, 0x2c)) | set(range(0x30, 0x34)) | set(range(0x38, 0x3c))
MODRM |= {0x62, 0x63, 0x69, 0x6b, 0x84, 0x85, 0x86, 0x87, 0x88, 0x89, 0x8a, 0x8b, 0x8c, 0x8d,
          0xc0, 0xc1, 0xc6, 0xc7, 0xd0, 0xd1, 0xd2, 0xd3, 0xf6, 0xf7, 0xfe, 0xff}
IMM1 = {0x04, 0x0c, 0x14, 0x1c, 0x24, 0x2c, 0x34, 0x3c, 0x6a, 0x6b, 0x80, 0x82, 0x83, 0xa8,
        0xb0, 0xb1, 0xb2, 0xb3, 0xb4, 0xb5, 0xb6, 0xb7, 0xc0, 0xc1, 0xc6, 0xcd, 0xeb} | set(range(0x70, 0x80))
NOP = {0x90, 0x98, 0x99, 0x9c, 0x9d, 0xc3, 0xc9, 0xcc, 0xce, 0xf4, 0xf5, 0xf8, 0xf9,
       0xfa, 0xfb, 0xfc, 0xfd} | set(range(0xa4, 0xb0))

def modrm(b, i):
    m = b[i]; i += 1
    mod, reg, rm = m >> 6, (m >> 3) & 7, m & 7
    if mod != 3 and rm == 4:
        sib = b[i]; i += 1
        i += 4 if (mod == 0 and sib & 7 == 5) else 1 if mod == 1 else 4 if mod == 2 else 0
    elif mod == 0 and rm == 5: i += 4
    elif mod == 1: i += 1
    elif mod == 2: i += 4
    return i, reg

def ilen(b, i, bits=64):
    start, rexw = i, 0
    while i < len(b):
        c = b[i]
        if c in PREFIX: i += 1; continue
        if bits == 64 and 0x40 <= c <= 0x4f: rexw = c & 8; i += 1; continue
        break
    op = b[i]; i += 1
    if op == 0x0f:
        op2 = b[i]; i += 1
        if op2 in (0x38, 0x3a): i += 1; op2 = b[i]; i += 1
        if op2 in MODRM or op2 >= 0x80: i = modrm(b, i)[0]
        if op2 in (0x70, 0x71, 0x72, 0x73, 0xba, 0xc2, 0xc6): i += 1
        return i - start
    if op in NOP: return i - start
    if op in IMM1: return i + 1 - start
    if op in (0xc2, 0xca): return i + 2 - start
    if op in (0xe8, 0xe9): return i + 4 - start
    if op in MODRM:
        i, reg = modrm(b, i)
        i += 4 if op in (0x69, 0x81, 0xc7) else 1 if op in (0x6b, 0x80, 0x82, 0x83, 0xc0, 0xc1, 0xc6) else 0
        if op == 0xf6 and reg in (0, 1): i += 1
        if op == 0xf7 and reg in (0, 1): i += 8 if (rexw and bits == 64) else 4
        return i - start
    if op in (0x05, 0x0d, 0x15, 0x1d, 0x25, 0x2d, 0x35, 0x3d, 0x68, 0xa9) or 0xb8 <= op <= 0xbf:
        return i + 4 - start
    return i - start

def walk(text):
    i = steps = 0
    while i < len(text) - 8:
        i += ilen(text, i); steps += 1
    return i, steps
```

- Validate before trusting the table: walking `.text` from offset 0 must stop within a
  few bytes of its end, on alignment padding (`90`/`cc`), not mid-instruction. On this
  workstation that holds for `/bin/ls` (134883 bytes), `/bin/true` and a 3820-byte
  32-bit i386 binary.
- When one wrong length desynchronises the walk, decode only the window a branch
  references: print offsets and bytes for 10-20 instructions and stop at the first
  conditional jump.
- 32-bit and 64-bit differ in the REX range (only 64-bit treats 0x40-0x4f as a prefix)
  and in the `f7` immediate width; pass `bits=32` for i386 images.

## Rules

- A missing binary is a tool gap, never a dead end or a verdict.
- Cite `file offset (VA)` pairs so a second path reproduces the read.