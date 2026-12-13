#!/usr/bin/env python3
"""Zero-dependency PCAP / PCAPNG header, link-layer, and packet counter (Python 3 stdlib)."""

from __future__ import annotations

import argparse
import pathlib
import struct
import sys

LINKTYPES = {
    1: "Ethernet (EN10MB)",
    101: "Raw IP",
    105: "IEEE 802.11 Wireless",
    113: "Linux cooked SLL",
    127: "IEEE 802.11 RadioTap",
    189: "USB Linux",
    201: "Bluetooth HCI H4",
    220: "USB Linux mmapped",
    249: "USBPcap",
    276: "Linux cooked SLL2",
}


def inspect_pcap(data: bytes, endian: str, nano: bool) -> None:
    if len(data) < 24:
        print("pcap: truncated global header")
        return
    maj, minv, _tz, _sig, snaplen, link = struct.unpack(f"{endian}HHiiii", data[4:24])
    pos = 24
    count = 0
    total_bytes = 0
    first_ts: float | None = None
    last_ts: float | None = None
    scale = 1e-9 if nano else 1e-6
    while pos + 16 <= len(data):
        sec, sub, incl_len, _orig_len = struct.unpack(f"{endian}IIII", data[pos : pos + 16])
        pos += 16
        if pos + incl_len > len(data):
            break
        ts = sec + sub * scale
        if first_ts is None:
            first_ts = ts
        last_ts = ts
        count += 1
        total_bytes += incl_len
        pos += incl_len
    dur = (last_ts - first_ts) if (first_ts is not None and last_ts is not None) else 0.0
    print(
        f"format=PCAP v{maj}.{minv} endian={'LE' if endian == '<' else 'BE'} snaplen={snaplen} link={LINKTYPES.get(link, link)}"
    )
    print(f"packets={count} captured_bytes={total_bytes} duration={dur:.3f}s")


def inspect_pcapng(data: bytes) -> None:
    pos = 0
    blocks = 0
    epb = 0
    ifaces: list[str] = []
    comments: list[str] = []
    while pos + 12 <= len(data):
        btype, blen = struct.unpack("<II", data[pos : pos + 8])
        if blen < 12 or pos + blen > len(data):
            break
        blocks += 1
        body = data[pos + 8 : pos + blen - 4]
        if btype == 0x00000001 and len(body) >= 8:  # IDB
            link = struct.unpack("<H", body[:2])[0]
            ifaces.append(str(LINKTYPES.get(link, link)))
        elif btype == 0x00000006:  # EPB
            epb += 1
        elif btype == 0x0A0D0D0A and len(body) > 16:  # SHB options
            opt_pos = 16
            while opt_pos + 4 <= len(body):
                code, olen = struct.unpack("<HH", body[opt_pos : opt_pos + 4])
                opt_pos += 4
                if code == 0:
                    break
                val = body[opt_pos : opt_pos + olen]
                if code == 1:
                    comments.append(val.decode("utf-8", errors="replace"))
                opt_pos += (olen + 3) & ~3
        pos += blen
    print(f"format=PCAPNG blocks={blocks} enhanced_packets={epb} interfaces={ifaces or ['unknown']}")
    if comments:
        print(f"shb_comments={comments[:3]}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect PCAP/PCAPNG headers and packet counts (read-only).")
    parser.add_argument("path", type=pathlib.Path, help="Path to .pcap or .pcapng file")
    args = parser.parse_args()
    if not args.path.is_file():
        print(f"error: file not found: {args.path}", file=sys.stderr)
        return 1
    data = args.path.read_bytes()
    magic = data[:4]
    if magic == b"\xd4\xc3\xb2\xa1":
        inspect_pcap(data, "<", False)
    elif magic == b"\xa1\xb2\xc3\xd4":
        inspect_pcap(data, ">", False)
    elif magic == b"\x4d\x3c\xb2\xa1":
        inspect_pcap(data, "<", True)
    elif magic == b"\xa1\xb2\x3c\x4d":
        inspect_pcap(data, ">", True)
    elif magic == b"\x0a\x0d\x0d\x0a":
        inspect_pcapng(data)
    else:
        print(f"unrecognized capture magic: {magic.hex()}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
