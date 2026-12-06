---
name: ctf-forensics
description: Investigates digital forensics, memory dumps, disk images, packet captures, and steganography artifacts using modern tools including Volatility 3, tshark, Sleuth Kit, binwalk, and exiftool. Use for DFIR, PCAP, file-carving, and stego CTF challenges.
license: MIT
compatibility: python3 >= 3.10, tshark, volatility3 (vol), sleuthkit (mmls/fls/icat), binwalk, exiftool, steghide, zsteg, stegseek.
metadata:
  category: forensics
  version: "1.1.0"
  upstream: "ljagiello/ctf-skills & Cristallin2006/DSH-CTF-Mode (MIT, rewritten)"
---

# CTF Digital Forensics & DFIR

Perform structured, reproducible forensic extraction across files, memory images, filesystems, packet captures, and steganographic media. Always work on read-only copies and preserve SHA-256 evidence hashes.

## Step 1 — Universal Artifact Triage

Run the bundled Python 3 analyzer before invoking heavyweight tools:

```bash
python3 scripts/artifact_triage.py <target-file>
```

Check immediately:
- Real magic header vs. file extension (`file -b <target>`).
- Trailing bytes past format EOF markers (PNG `IEND`, JPEG `FFD9`, ZIP EOCD, PDF `%%EOF`).
- Metadata tags (`exiftool <target>`) and embedded containers (`binwalk <target>`).

## Step 2 — Route by Evidence Type

1. **Network Captures (`.pcap`, `.pcapng`)** → Load [references/network-and-pcap.md](references/network-and-pcap.md)
   - Protocol hierarchy (`tshark -r cap.pcapng -q -z io,phs`), conversations, exported HTTP/SMB/FTP objects, DNS/ICMP covert channels, USB HID keystroke decoding, and TLS keylog decryption (`-o tls.keylog_file:...`).
2. **Memory & Disk Images (`.raw`, `.vmem`, `.dd`, `.img`, `.E01`)** → Load [references/disk-and-memory.md](references/disk-and-memory.md)
   - Use **Volatility 3** (`vol -f dump.raw windows.info`, `windows.pslist`, `windows.cmdline`, `windows.filescan`, `linux.bash`)—never legacy Volatility 2 `vol.py`.
   - Use The Sleuth Kit (`mmls`, `fls -r -p`, `icat`) on unmounted disk images to recover deleted files and NTFS ADS/MFT entries.
3. **Steganography & Media (PNG, JPEG, BMP, WAV, PDF)** → Load [references/stego-and-media.md](references/stego-and-media.md)
   - Check PNG chunk integrity/dimensions (`pngcheck -v`), LSB planes (`zsteg`), JPEG metadata/passphrase embedding (`steghide`/`stegseek`), and audio spectrograms (`sox`/`sonic-visualiser`).

## Step 3 — Reproducible Evidence Rules

- Record exact packet frame numbers, inode numbers, byte offsets, or PIDs for every recovered artifact.
- If an extracted binary or archive needs code-level understanding, hand off cleanly to `ctf-reverse` or `ctf-malware`.

## References & Helpers

- [references/network-and-pcap.md](references/network-and-pcap.md) — `tshark` triage, protocol object export, and USB/TLS workflows.
- [references/disk-and-memory.md](references/disk-and-memory.md) — Volatility 3 plugins, Sleuth Kit commands, and Linux/Windows artifacts.
- [references/stego-and-media.md](references/stego-and-media.md) — Image/audio/document steganography checks and modern flags.
- [scripts/artifact_triage.py](scripts/artifact_triage.py) — Zero-dependency Python 3 magic, entropy, and trailer inspection script.
