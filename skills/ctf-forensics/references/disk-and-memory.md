# Disk & Memory Forensics (Volatility 3 & Sleuth Kit)

## Volatility 3 Workflow (Modern Python 3 Standard)

Never invoke deprecated Volatility 2 (`vol.py --profile=...`). Volatility 3 auto-detects symbol tables:

```bash
# Windows RAM dumps
vol -f memory.raw windows.info
vol -f memory.raw windows.pstree
vol -f memory.raw windows.cmdline
vol -f memory.raw windows.filescan | grep -iE 'flag|secret|desktop|zip|txt'
vol -f memory.raw windows.dumpfiles --virtaddr 0x<addr>
vol -f memory.raw windows.envars

# Linux RAM dumps (requires matching ISF symbol JSON in symbols/)
vol -f memory.lime linux.pslist
vol -f memory.lime linux.bash
vol -f memory.lime linux.lsof
```

## Disk Images (The Sleuth Kit)

```bash
mmls disk.img                                 # Partition table & sector offsets
fls -o <start_sector> -r -p disk.img          # Recursive listing (includes * deleted entries)
icat -o <start_sector> disk.img <inode> > out # Recover file by inode
```

## High-Yield OS Artifacts

- **Windows:** Event Logs (`*.evtx` via `evtx_dump`), Registry hives (`SAM`/`SYSTEM`/`SOFTWARE`/`NTUSER.DAT` via `regipy`), Prefetch, `$MFT`, PowerShell `ConsoleHost_history.txt`.
- **Linux:** `/var/log/auth.log`, `~/.bash_history`, `/etc/crontab`, systemd units, journalctl logs, deleted open descriptors.
