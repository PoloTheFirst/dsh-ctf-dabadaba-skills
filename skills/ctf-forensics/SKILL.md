---
name: ctf-forensics
description: Investigates disk images, RAM dumps, Windows artifacts (Eric Zimmerman suite, Registry, EVTX, MFT), Linux/macOS logs, SQLite/ESE/MDB databases, documents (PDF/Office/email), Git repos, and 3D G-code using Volatility 3, MemProcFS, Sleuth Kit, Autopsy, Plaso, Chainsaw, Hayabusa, and qpdf.
license: MIT
compatibility: python3 >= 3.10, volatility3 (vol), sleuthkit, sqlite3, qpdf, pdfdetach, binwalk, unblob, foremost, scalpel; optional MemProcFS, autopsy, photorec, ddrescue, chainsaw, hayabusa, zircolite, Eric Zimmerman tools, regipy, plaso, Timesketch, mac_apt, oletools, msoffcrypto-tool, mdb-tools.
metadata:
  category: forensics
  version: "1.3.0"
  upstream: "ljagiello/ctf-skills, Ehekatl CTF Tools & CTF Tooling Atlas (MIT)"
---

# CTF Digital Forensics & DFIR

Perform reproducible, read-only forensic investigation across filesystems, memory captures, Windows/Linux/macOS host artifacts, databases, documents, and niche formats. Route PCAPs to `ctf-network` and image/audio stego to `ctf-stego`.

## Step 1 — Universal Artifact Intake

```bash
sha256sum <target-file> && file -b <target-file>
python3 scripts/artifact_triage.py <target-file>
binwalk <target-file>
unblob -e ./unblob_out <target-file> 2>/dev/null || true
```

Always work on read-only copies and preserve original SHA-256 digests (`dcfldd`/`dc3dd`/`ddrescue` for acquisition).

## Step 2 — Route by Forensic Artifact Scenario

| Artifact Scenario | Core Tools | Reference Guide |
| :--- | :--- | :--- |
| Memory RAM dumps (`.raw`, `.vmem`, `.dmp`, `.lime`, `hiberfil`) | `Volatility 3` (`vol -f`), `MemProcFS`, `Rekall`, `bulk_extractor`, `YARA`, `strings` | [references/disk-and-memory.md](references/disk-and-memory.md) |
| Disk images & carving (`.dd`, `.E01`, `.aff`, `.vmdk`, ext4/NTFS/FAT/HFS+/APFS/VSS/LUKS) | `Sleuth Kit`, `Autopsy`, `PhotoRec`/`TestDisk`, `foremost`/`scalpel`, `ddrescue`, `ewfmount`/`afflib`, `ntfsundelete`/`ext4magic`/`fatcat`/`apfs-fuse`/`libvshadow`, `dislocker`, `guestfish` | [references/disk-and-memory.md](references/disk-and-memory.md) |
| Windows, Linux & macOS DFIR artifacts, timelines & databases (SQLite/ESE/MDB) | **Eric Zimmerman suite** (`MFTECmd`, `PECmd`, `LECmd`, `JLECmd`, `RBCmd`, `ShellBagsExplorer`, `AmcacheParser`, `AppCompatCacheParser`, `SRUMECmd`, `EvtxECmd`, `RECmd`, `KAPE`, `Timeline Explorer`), `Chainsaw`, `Hayabusa`, `Zircolite`/`Sigma`, `Sysinternals`, `Hindsight`, `mac_apt`/`APOLLO`, `plaso`/`Timesketch`, `Velociraptor`/`osquery`, `sqlite3 -readonly`, `mdb-tools`/`esedbexport` | [references/os-logs-and-databases.md](references/os-logs-and-databases.md) |
| Documents (PDF, OOXML, OLE2, RTF, `.pst`/`.eml`), Git repos, 3D `.gcode`/`.stl` | `qpdf`, `pdfdetach`, `pdf-parser`, `peepdf`, `pdfcpu`, `Origami`, `mutool`, `oletools`, `XLMMacroDeobfuscator`, `pcodedmp`, `msoffcrypto-tool`, `readpst`, `git fsck`, `NCViewer`/`trimesh` | [references/documents-git-and-niche.md](references/documents-git-and-niche.md) |

## Step 3 — Reproducible Evidence Discipline

- Record exact inode numbers, partition offsets, memory PIDs/symbol profiles, Event Record IDs, or PDF object numbers.
- Correlate multiple independent timelines (MFT/USN, EVTX, Prefetch/Amcache/SRUM, browser SQLite + `-wal`/`-shm`, unified logs) before asserting root cause.

## References & Helpers

- [references/disk-and-memory.md](references/disk-and-memory.md) — Volatility 3, `MemProcFS`, Sleuth Kit, filesystem undelete (`ntfsundelete`/`ext4magic`/`fatcat`/`apfs-fuse`/`libvshadow`), and E01/LUKS mounting.
- [references/os-logs-and-databases.md](references/os-logs-and-databases.md) — Eric Zimmerman tools, `Chainsaw`/`Hayabusa`/`Zircolite`, Registry/Prefetch/SRUM, Linux/macOS (`mac_apt`/`APOLLO`), `Plaso`/`Timesketch`, and SQLite/MDB/ESE inspection.
- [references/documents-git-and-niche.md](references/documents-git-and-niche.md) — `qpdf`/`peepdf`/`pdfcpu`/`Origami`, `oletools`/`XLMMacroDeobfuscator`/`pcodedmp`/`msoffcrypto-tool`, `.pst`/`.msg`, Git recovery, and 3D `.gcode`/`.stl`.
- [scripts/artifact_triage.py](scripts/artifact_triage.py) — Zero-dependency Python 3 magic, entropy, and PNG/JPEG trailer inspector.
