---
name: ctf-forensics
description: MUST load before bash on a disk image, memory dump, registry hive, or log set. Investigates Windows artifacts (Registry, EVTX, MFT), Linux/macOS logs, SQLite/ESE databases, PDF/Office documents, Git repos, and 3D G-code with Volatility 3, Sleuth Kit, Plaso, and Chainsaw.
license: MIT
compatibility: python3 >= 3.10, volatility3 (vol), sleuthkit, sqlite3, qpdf, pdfdetach, binwalk, unblob, foremost, scalpel; optional MemProcFS, autopsy, photorec, ddrescue, chainsaw, hayabusa, zircolite, Eric Zimmerman tools, regipy, plaso, Timesketch, mac_apt, oletools, msoffcrypto-tool, mdb-tools.
metadata:
  category: forensics
  version: "1.8.4-dev.1"
  upstream: "ljagiello/ctf-skills, Ehekatl CTF Tools & CTF Tooling Atlas (MIT)"
---

# CTF Digital Forensics & DFIR

Perform reproducible, read-only forensic investigation across filesystems, memory captures, Windows/Linux/macOS host artifacts, databases, documents, and niche formats. Route pure protocol PCAPs to `ctf-network` and image/audio stego to `ctf-stego`; a PCAP whose flag lives inside a delivered implant stays here.

## Step 1 — Universal Artifact Intake

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
sha256sum <target-file> && file -b <target-file>
python3 scripts/artifact_triage.py <target-file>
binwalk <target-file>
unblob -e ./unblob_out <target-file> 2>/dev/null || true
```

Always work on read-only copies and preserve original SHA-256 digests (`dcfldd`/`dc3dd`/`ddrescue` for acquisition).

- **Zero-byte-stripped ELF:** if `file` reports an unknown architecture and a byte census finds no `0x00` in the blob, decode instructions with the implied zero padding, confirm the restored stride from a constant `lea` target, and require `main`'s `call rel32` targets to land on integer multiples of that stride before naming the flag.

## Step 2 — Route by Forensic Artifact Scenario

| Artifact Scenario | Core Tools | Reference Guide |
| :--- | :--- | :--- |
| Memory RAM dumps (`.raw`, `.vmem`, `.dmp`, `.lime`, `hiberfil`) | `Volatility 3` (`vol -f`), `MemProcFS`, `Rekall`, `bulk_extractor`, `YARA`, `strings` | [references/disk-and-memory.md](references/disk-and-memory.md) |
| Disk images & carving (`.dd`, `.E01`, `.aff`, `.vmdk`, ext4/NTFS/FAT/HFS+/APFS/VSS/LUKS) | `Sleuth Kit`, `Autopsy`, `PhotoRec`/`TestDisk`, `foremost`/`scalpel`, `ddrescue`, `ewfmount`/`afflib`, `ntfsundelete`/`ext4magic`/`fatcat`/`apfs-fuse`/`libvshadow`, `dislocker`, `guestfish` | [references/disk-and-memory.md](references/disk-and-memory.md) |
| Windows, Linux & macOS DFIR artifacts, timelines & databases (SQLite/ESE/MDB) | **Eric Zimmerman suite** (`MFTECmd`, `PECmd`, `LECmd`, `JLECmd`, `RBCmd`, `ShellBagsExplorer`, `AmcacheParser`, `AppCompatCacheParser`, `SRUMECmd`, `EvtxECmd`, `RECmd`, `KAPE`, `Timeline Explorer`), `Chainsaw`, `Hayabusa`, `Zircolite`/`Sigma`, `Sysinternals`, `Hindsight`, `mac_apt`/`APOLLO`, `plaso`/`Timesketch`, `Velociraptor`/`osquery`, `sqlite3 -readonly`, `mdb-tools`/`esedbexport` | [references/os-logs-and-databases.md](references/os-logs-and-databases.md) |
| Documents (PDF, OOXML, OLE2, RTF, `.pst`/`.eml`), Git repos, 3D `.gcode`/`.stl` | `qpdf`, `pdfdetach`, `pdf-parser`, `peepdf`, `pdfcpu`, `Origami`, `mutool`, `oletools`, `XLMMacroDeobfuscator`, `pcodedmp`, `msoffcrypto-tool`, `readpst`, `git fsck`, `NCViewer`/`trimesh` | [references/documents-git-and-niche.md](references/documents-git-and-niche.md) |
| PCAP carrying a malicious implant (RAT / beacon C2) | `tshark -r cap.pcap --export-objects http,./http_out`, `dnSpyEx`/`ILSpy`, `strings -el`, `CyberChef`, `openssl`: mine `#US` UTF-16 tokens and `<PrivateImplementationDetails>` blobs as (password, salt) candidates, validate `Rfc2898DeriveBytes(pw, salt, 1000)` + AES-256-CBC on one known command token (`getinfo-0`), then decrypt both C2 directions | [references/disk-and-memory.md](references/disk-and-memory.md) |

## Step 3 — Reproducible Evidence Discipline

- Record exact inode numbers, partition offsets, memory PIDs/symbol profiles, Event Record IDs, or PDF object numbers.
- Correlate multiple independent timelines (MFT/USN, EVTX, Prefetch/Amcache/SRUM, browser SQLite + `-wal`/`-shm`, unified logs) before asserting root cause.

## References & Helpers

- [references/disk-and-memory.md](references/disk-and-memory.md) — Volatility 3, `MemProcFS`, Sleuth Kit, filesystem undelete (`ntfsundelete`/`ext4magic`/`fatcat`/`apfs-fuse`/`libvshadow`), and E01/LUKS mounting.
- [references/os-logs-and-databases.md](references/os-logs-and-databases.md) — Eric Zimmerman tools, `Chainsaw`/`Hayabusa`/`Zircolite`, Registry/Prefetch/SRUM, Linux/macOS (`mac_apt`/`APOLLO`), `Plaso`/`Timesketch`, and SQLite/MDB/ESE inspection.
- [references/documents-git-and-niche.md](references/documents-git-and-niche.md) — `qpdf`/`peepdf`/`pdfcpu`/`Origami`, `oletools`/`XLMMacroDeobfuscator`/`pcodedmp`/`msoffcrypto-tool`, `.pst`/`.msg`, Git recovery, and 3D `.gcode`/`.stl`.
- [references/windows-and-network-artifacts.md](references/windows-and-network-artifacts.md) — registry/EVTX/MFT/prefetch/SRUM parsers, timeline discipline, memory plugins, pcap reassembly and TLS decryption.
- [scripts/artifact_triage.py](scripts/artifact_triage.py) — Zero-dependency Python 3 magic, entropy, and PNG/JPEG trailer inspector.
