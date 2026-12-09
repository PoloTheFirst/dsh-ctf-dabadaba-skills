# Disk & Memory Forensics (Volatility 3, MemProcFS, Sleuth Kit & Carving)

## Memory Forensics (RAM Dumps: `.raw`, `.vmem`, `.dmp`, `.lime`)

- **Volatility 3 (`vol -f`, modern Python 3 standard — never legacy Volatility 2 `vol.py`):**
  ```bash
  vol -f memory.raw windows.info
  vol -f memory.raw windows.pstree
  vol -f memory.raw windows.cmdline
  vol -f memory.raw windows.netscan
  vol -f memory.raw windows.filescan | grep -iE 'flag|secret|desktop|zip|txt|kdbx'
  vol -f memory.raw windows.dumpfiles --virtaddr 0x<addr>
  vol -f memory.raw windows.envars
  vol -f memory.raw windows.registry.hivelist
  # Linux dumps (match ISF JSON symbol pack in symbols/)
  vol -f memory.lime linux.pslist && vol -f memory.lime linux.bash && vol -f memory.lime linux.lsof
  ```
- **MemProcFS:** Mounts a RAM capture as a live FUSE directory tree (`MemProcFS -device memory.raw -mount /mnt/mem`), allowing standard `ls`/`grep`/`cat` inspection of `/mnt/mem/name/<proc>/`, registry hives, and forensic timelines.
- **Unstructured carving:** Run `bulk_extractor -o ./be_out memory.raw` to carve emails, URLs, PCAPs, and compressed blobs independently of OS symbols.

## Disk Images & File Carving (`.dd`, `.img`, `.E01`, `.vmdk`, `.vhd`)

```bash
# Partition table, filesystem metadata, recursive listing (* = deleted), and inode extraction
mmls disk.img
fsstat -o <start_sector> disk.img
fls -o <start_sector> -r -p disk.img
icat -o <start_sector> disk.img <inode> > recovered.bin
istat -o <start_sector> disk.img <inode>
```

- **GUI & Carving Tools:** Browse full timelines in **Autopsy**; carve unallocated/header-based files from raw images using **PhotoRec / TestDisk**, **Foremost**, or **Scalpel**.
- **Specialized & Encrypted Containers:**
  - EnCase `.E01`: mount raw stream with `ewfmount image.E01 /mnt/ewf`.
  - ext2/3/4 deleted journals: inspect read-only with `debugfs -R "lsdel" ext4.img`.
  - BitLocker: `dislocker -V bitlocker.img -u<pass> -- /mnt/bitlocker`; LUKS: `cryptsetup open --readonly`.
  - VM disks (`.vmdk`/`.qcow2`/`.vhd`): inspect safely with `guestfish --ro -a disk.qcow2 -i` or `qemu-nbd --read-only`.

## Extended Acquisition, Filesystem Recovery & Volume Tools (Atlas)

- **Forensic imaging:** `dcfldd` / `dc3dd` (inline hashing during acquisition), `ddrescue` (failing media recovery), `guymager`, `afflib` (AFF images), `pyewf` / `pytsk3` (scripted Python access to E01/TSK).
- **Filesystem-specific recovery:**
  - **NTFS:** `ntfsundelete`, `ntfscat`, `ntfsls`, `ntfsinfo`, `ntfscluster`, `libvshadow` / `vshadowmount` (Volume Shadow Copies).
  - **ext2/3/4:** `debugfs`, `extundelete`, `ext4magic`.
  - **FAT / HFS+ / APFS:** `fatcat`, `mtools`, `hfsutils`/`hfsplus`, `apfs-fuse` / `libfsapfs`.
- **Memory fallbacks & artifacts:** `Rekall`, `volatility-workbench`, `WinPmem`/`LiME`/`AVML` (acquisition context), `hiberfil.sys` & `pagefile.sys` string/object inspection, and `YARA` scanning against raw memory dumps.

## Handout Media Review

- **Pixels are evidence:** a text-only leak scan passes author screenshots that carry the answer in a solved terminal; treat every shipped image as a candidate container.
  - Trap: concluding 'no leak' from `strings`/`grep` when the handout ships screenshots under `assets/`.
  - Fallback: for each image of at least 100 KB, OCR it or eyeball terminal, chat, and browser chrome, then compare the rendered text against the manifest digest.
  - Verify: the OCR'd token hashes to the manifest digest, or the audit row records the file as reviewed and clean.

## Small-Text Carve & Render

- **Trigger:** a carved stream yields a small image of tens of KB whose line of about 12 px glyphs carries a 1 px drop shadow and no shipped font matches.
- De-shadow as `g = clip(ink - 0.55 * shift(ink, 1, 1), 0, 1)`, threshold at the ink midpoint, then emit 20-30x NEAREST per-glyph slices plus a bottom-aligned montage for reading.
- Escalate to an OCR or vision reader when template matching stays degenerate across the plausible fonts and baselines; keep the montage as evidence and do not transcribe a glyph the render does not resolve.

## PCAP to Carved Implant Chain

- **Exploit traffic is the artifact:** a broker capture may carry an exploit frame (for example OpenWire on port 61616), a class name in an exception body, and a delivered implant with embedded key material.
  - Trap: stopping at protocol decode when the delivered payload is the point.
  - Fallback: carve each stream to disk, identify the implanted PE/.NET assembly, then recover its salt and key material from managed metadata.
  - Verify: the decrypted payload starts with the expected container magic and contains the flag text.
