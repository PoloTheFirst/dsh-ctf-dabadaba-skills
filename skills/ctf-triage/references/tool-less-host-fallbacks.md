# Tool-less Host Fallbacks

Triggered when a recipe names a tool that is not on PATH. Record the gap in the
ledger as a tool failure, take the stdlib route below, and leave the verdict
unchanged: a missing binary is not a missing payout.

## Capability check

Run once per host, before the first tool call of the challenge.

```bash
for t in python3 tshark objdump readelf exiftool binwalk steghide unzip 7z ghidra ghidraRun docker vol.py volatility; do
  command -v "$t" >/dev/null 2>&1 && echo "ok:$t" || echo "miss:$t"
done
python3 - <<'PY'
import importlib.util as u
for m in ("pwn", "z3", "PIL", "scapy", "elftools"):
    print(("ok:" if u.find_spec(m) else "miss:") + m)
PY
```

`command -v` sees PATH only, so a vendored `ghidraRun` or `vol.py` needs its own
path check. Windows: `Get-Command <tool>` instead, and run the same module probe.

## Mapping: missing binary -> stdlib route

| missing | stdlib-only recipe |
| --- | --- |
| `tshark` | Fragment A (pcapng: section-header magic `0x0a0d0d0a`, Enhanced Packet block type `6`, endianness from the section BOM) or the classic-pcap variant (24-byte header, `IIII` record header, payload after 16 bytes). `scapy.all.rdpcap` only when `scapy` imports. |
| `objdump` / `readelf` | Fragment B: `struct` header, section-header and program-header decode; then hand-disassemble only the opcode window you need (`e8` call target = `next_ip + rel32`, `48 8d 3d` = `lea rdi,[rip+disp32]`, `0f 05` = `syscall`; AArch64 `d4000001` = `svc #0`). Name symbols from `.symtab`/`.dynsym` strings rather than guessing. |
| `exiftool` | Fragment C: JPEG `FF` marker walk (APPn `0xE0..0xEF`, segment length includes itself, stop at `0xDA` SOS) and PNG chunk walk (`>I4s` length/type, data, `12+n` stride). `PIL.Image.open(p).info` and `._getexif()` only when PIL imports. |
| `binwalk` | Magic census by offset over png/zip/gzip/7z/xz/bzip2 signatures, then bounded inflate attempts only at `78 01`, `78 5e`, `78 9c` and `78 da` offsets via `zlib.decompressobj()`, catching `zlib.error`; cap candidates at 64. Log every hit with its offset before extracting. |
| `steghide` | No stdlib equivalent: record `miss:steghide`, state that passphrase payloads were not tested, then compare per-channel LSB means (`sum(p[k] for p in px)/len(px)/255`, clean ~0.5) and palette anomalies (`im.getcolors()`, unreferenced palette indices). |
| `unzip` / `7z` | `zipfile.ZipFile(p).namelist()` first, reject absolute or `..` members, then `extractall` into a fresh directory; `tarfile.open(p).getnames()` for tar/tgz. CLI shortcut: `python -m zipfile -e handout.zip out`. |
| `ghidra` | No offline decompiler: read the `objdump -d` window when present, else decode the bytes; follow `call rel32` targets, `ff 25` PLT thunks and `.rodata` offsets from `lea`/`mov` immediates, and draw the control-flow edges before reading logic. Never cite pseudocode you could not generate. |
| `docker` / `volatility` | Not replaceable offline: a memory image needs a matching profile and symbols, and a container needs its layer tarball. Record the gap; if the handout ships a saved image, read `manifest.json` and layer `tar` members for files only, never as memory. |

## Fragments

```python
# A - pcapng block walk, then the classic-pcap variant
import struct
d = open("capture.pcapng", "rb").read()
e = "<" if struct.unpack("<I", d[8:12])[0] == 0x1A2B3C4D else ">"
off, frames = 0, []
while off + 12 <= len(d):
    typ, blen = struct.unpack(e + "II", d[off:off+8])
    if typ == 6:
        caplen = struct.unpack(e + "I", d[off+20:off+24])[0]
        frames.append(d[off+28:off+28+caplen])
    off += blen if blen >= 12 else len(d)

d = open("capture.pcap", "rb").read()
e = "<" if d[:4] in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1") else ">"
off, frames = 24, []
while off + 16 <= len(d):
    caplen = struct.unpack(e + "IIII", d[off:off+16])[2]
    frames.append(d[off+16:off+16+caplen])
    off += 16 + caplen
```

```python
# B - ELF header, first section header and first program header
import struct
d = open("artifact", "rb").read()
assert d[:4] == b"\x7fELF"
e = "<" if d[5] == 1 else ">"
fmt = e + ("HHIQQQIHHHHHH" if d[4] == 2 else "HHIIIIIHHHHHH")
hdr = struct.unpack(fmt, d[16:64] if d[4] == 2 else d[16:52])
shoff, phentsize, phnum, shentsize, shnum = hdr[5], hdr[8], hdr[9], hdr[10], hdr[11]
shfmt, phfmt = (e + "IIQQQQIIQQ", e + "IIQQQQQQ") if d[4] == 2 else (e + "IIIIIIIIII", e + "IIIIIIII")
sh = struct.unpack(shfmt, d[shoff:shoff+shentsize]) if shnum else None
ph = struct.unpack(phfmt, d[hdr[4]:hdr[4]+phentsize]) if phnum else None
```

```python
# C - JPEG segment walk; PNG: 8-byte signature, then >I4s length/type, 12+n stride
import struct
b = open("image.jpg", "rb").read()
i = 2
while i + 4 <= len(b) and b[i] == 0xFF:
    marker, seglen = b[i+1], struct.unpack(">H", b[i+2:i+4])[0]
    if marker == 0xDA:
        break
    print(hex(marker), seglen, b[i+4:i+4+min(seglen-2, 32)])
    i += 2 + seglen
```

## Firmware without vendor tools

Intel HEX to a flat image: parse records by type - `00` data, `01` EOF, `02`
extended segment address, `04` extended linear address, `05` start linear
address - and check the type-`03` start segment entry before the reset vector.
Split application from bootloader at the interrupt vector table (reset address
first, then handler vectors); a second table marks a second image. With no
ASCII strings, decode unrolled port-writer blocks: `ldi r22,imm` / `ld r24,Y` /
`call <port writer>` / fixed delay, project the immediates as bit planes, and
keep the packing that yields ASCII; confirm by emulating the reset vector over
the decoded bytes.

## Decoded payload is an image

Decode PNG with stdlib `zlib` and the five filters (None, Sub, Up, Average,
Paeth) before any OCR. Try ink-bitmap ASCII art first: threshold, find the cell
advance, score each cell by template NCC at the font advance, and apply
pixel-structure rules for `1/l/i/I` (stem and serif), `0/O` (inner ring), `@/D`
(counter shape). If stdout caps near 20 KB, slice the base64 output
(`base64 -w0 | cut -c$((i*16000+1))-$(((i+1)*16000))`) and rejoin it on the host.

## Windows host

- `SEC_E_NO_CREDENTIALS` from schannel means the Windows TLS stack rejected the
  client handshake: use `python -c "import ssl,urllib.request;..."` or the
  platform fetch instead of retrying the same client.
- No `unzip`: `python -m zipfile -e handout.zip out` or `Expand-Archive`.
- Binary read: `Get-Content -Encoding Byte -TotalCount 64 x.bin` (5.1) or
  `-AsByteStream` (7+); `[IO.File]::ReadAllBytes()` for whole-file work.

## x86-64 instruction length without objdump

- Length-only decoding is enough to find boundaries: consume prefixes (66, 67, F2, F3, REX 40-4F), the opcode, then ModRM/SIB/displacement (mod=00 base=101 => disp32, SIB base=101 with mod=00 => disp32), then the immediate width the opcode group dictates (83/6B imm8; 81/69/C7/68/B8-BF/E8/E9 imm32/imm64).
- Validate the walk before trusting it: start at a known function entry and step until the offset lands on the next alignment padding (a run of `cc` or `90`) or on a `ret`/`ud2`; a wrong table overruns by a few bytes and never lands.
- For a single comparison, decode only the window the branch references instead of the whole `.text`: read the bytes, print offsets and mnemonics for 10-20 instructions, and stop at the first conditional jump.


- A missing binary is a tool gap, never a dead end or a verdict.
- Fragments run read-only against a copy; extraction lands in a fresh directory.
- When a fallback answers the question, cite the fragment and its output in the
  ledger so a second independent path can reproduce it.
