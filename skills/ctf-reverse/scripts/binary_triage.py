#!/usr/bin/env python3
"""Read-only binary header, mitigation, and section entropy inspector (Python 3 stdlib)."""

from __future__ import annotations

import argparse
import collections
import math
import pathlib
import struct
import sys

ELF_MACHINES = {
    3: "x86",
    40: "ARM",
    62: "x86-64",
    183: "AArch64",
    243: "RISC-V",
}


def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = collections.Counter(data)
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def inspect_elf(data: bytes) -> None:
    if len(data) < 64:
        print("elf: truncated header")
        return
    ei_class = data[4]
    ei_data = data[5]
    bits = 64 if ei_class == 2 else 32 if ei_class == 1 else 0
    endian = "<" if ei_data == 1 else ">"
    e_type, e_machine = struct.unpack(f"{endian}HH", data[16:20])
    pie = e_type == 3
    arch = ELF_MACHINES.get(e_machine, f"machine({e_machine})")
    nx = "unknown"
    relro = "none"
    canary = b"__stack_chk_fail" in data

    if bits == 64:
        e_phoff, e_shoff = struct.unpack(f"{endian}QQ", data[32:48])
        e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx = struct.unpack(f"{endian}HHHHH", data[54:64])
        for i in range(e_phnum):
            off = e_phoff + i * e_phentsize
            if off + 8 > len(data):
                break
            p_type, p_flags = struct.unpack(f"{endian}II", data[off : off + 8])
            if p_type == 0x6474E551:  # PT_GNU_STACK
                nx = "enabled" if (p_flags & 1) == 0 else "disabled(RWX)"
            elif p_type == 0x6474E552:  # PT_GNU_RELRO
                relro = "present"
        print(
            f"format=ELF{bits} arch={arch} endian={'LE' if endian == '<' else 'BE'} pie={pie} nx={nx} relro={relro} canary_sym={canary}"
        )
        if e_shoff and e_shnum and e_shstrndx < e_shnum:
            str_hdr = e_shoff + e_shstrndx * e_shentsize
            if str_hdr + 40 <= len(data):
                sh_off, sh_size = struct.unpack(f"{endian}QQ", data[str_hdr + 24 : str_hdr + 40])
                strtab = data[sh_off : sh_off + sh_size]
                high_ent: list[str] = []
                for i in range(e_shnum):
                    sh = e_shoff + i * e_shentsize
                    if sh + 40 > len(data):
                        break
                    sh_name = struct.unpack(f"{endian}I", data[sh : sh + 4])[0]
                    sec_off, sec_size = struct.unpack(f"{endian}QQ", data[sh + 24 : sh + 40])
                    end_idx = strtab.find(b"\x00", sh_name)
                    name = strtab[sh_name:end_idx].decode("latin1") if end_idx != -1 else f"sec_{i}"
                    if sec_size > 0 and sec_off + sec_size <= len(data):
                        ent = shannon_entropy(data[sec_off : sec_off + sec_size])
                        if ent >= 7.0 or name in {".text", ".rodata", ".data", "UPX0", "UPX1"}:
                            high_ent.append(f"{name}({sec_size}B,H={ent:.2f})")
                if high_ent:
                    print("sections: " + ", ".join(high_ent[:12]))
    else:
        print(
            f"format=ELF{bits} arch={arch} endian={'LE' if endian == '<' else 'BE'} pie={pie} canary_sym={canary}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect binary headers, mitigations, and section entropy.")
    parser.add_argument("path", type=pathlib.Path, help="Path to target binary")
    args = parser.parse_args()
    if not args.path.is_file():
        print(f"error: file not found: {args.path}", file=sys.stderr)
        return 1
    data = args.path.read_bytes()
    print(f"file={args.path.name} size={len(data)} overall_entropy={shannon_entropy(data):.3f}")
    if data.startswith(b"\x7fELF"):
        inspect_elf(data)
    elif data.startswith(b"MZ"):
        print("format=PE/MZ (inspect headers with objdump/pefile)")
    elif data.startswith(b"\x00asm"):
        print("format=WebAssembly (WASM)")
    elif data.startswith(b"dex\n"):
        print("format=Android DEX")
    elif data[:4] in {b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf", b"\xce\xfa\xed\xfe", b"\xcf\xfa\xed\xfe"}:
        print("format=Mach-O")
    else:
        print("format=unrecognized_binary")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
