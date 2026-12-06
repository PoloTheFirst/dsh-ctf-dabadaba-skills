# OS Artifacts, Event Logs & SQLite Database Forensics

## Windows DFIR Triage (From Linux or Windows)

```bash
# Rapid Sigma-rule hunting & timeline generation on Windows Event Logs (*.evtx)
chainsaw hunt ./evtx/ -s ./sigma/ --mapping ./mappings/sigma-event-logs-all.yml
hayabusa csv-timeline -d ./evtx/ -o timeline.csv
evtx_dump Security.evtx | grep -iE '4624|4625|4688|4104|flag'

# Registry hive inspection (SAM, SYSTEM, SOFTWARE, NTUSER.DAT, Amcache)
regipy-dump-hive NTUSER.DAT | grep -iE 'Run|TypedPaths|UserAssist|RecentDocs'
hivexget SOFTWARE '\Microsoft\Windows\CurrentVersion\Run'

# NTFS $MFT, Prefetch, LNK, JumpLists & Recycle Bin ($I/$R)
analyzeMFT.py -f '$MFT' -o mft.csv
```

- Check Windows `ConsoleHost_history.txt`, `$Recycle.Bin` (`$I*` metadata + `$R*` payload), NTFS Alternate Data Streams (`fls` showing `file.txt:hidden`), and `Amcache.hve`/`SRUDB.dat`.

## Linux DFIR Triage

- Inspect `/var/log/auth.log`, `journalctl --file=system.journal`, `~/.bash_history` / `~/.zsh_history`, `/etc/crontab` & `/etc/systemd/system/`, `/etc/passwd`/`/etc/shadow`, SSH `authorized_keys`, and `docker`/`podman` overlay layers (`ctf-cloud`).

## SQLite & Browser Forensics

```bash
# Always copy .db WITH matching -wal and -shm sidecars before querying read-only
sqlite3 -readonly sample.db '.tables'
sqlite3 -readonly sample.db '.schema'
sqlite3 -readonly sample.db 'SELECT * FROM messages LIMIT 50;'
```

- Use **DB Browser for SQLite** for visual schema exploration, and scan raw unallocated SQLite free-list pages (`strings -a sample.db` or `sqlite-deleted-records-parser`) for deleted rows.
- For browser profiles (Chrome/Firefox), inspect `History`, `Cookies`, `Login Data`, `places.sqlite`, and `Cache_Data` / `HAR` logs.

## Eric Zimmerman Suite, macOS DFIR, Super-Timelines & Extended Databases (Atlas)

- **Eric Zimmerman Windows DFIR toolkit:**
  - `MFTECmd` (`$MFT`, `$UsnJrnl`), `PECmd` (Prefetch), `LECmd` (`.lnk` shortcuts), `JLECmd` (Jump Lists), `RBCmd` (`$Recycle.Bin`), `ShellBagsExplorer`, `AmcacheParser`, `AppCompatCacheParser` (ShimCache), `SRUMECmd` (SRUM network/app usage), `WxTCmd` (Windows 10+ Timeline), `EvtxECmd` (EVTX to CSV/JSON), `RECmd` (batch Registry queries), `KAPE`, and `Timeline Explorer`.
- **Event hunting & Sysinternals triage:** `Zircolite` (Sigma rules over EVTX/JSON), `DeepBlueCLI`, `Sysinternals` (`Autoruns`, `Sigcheck`, `Streams`, `Process Monitor` offline PML), `Hindsight` (Chromium browser history/cache/cookies).
- **Linux & macOS host artifacts:**
  - **Linux:** `auditd`/`ausearch`/`aureport`, `sysdig`, `falco`, `osquery`, `wtmp`/`btmp`/`lastlog`, `/etc/ld.so.preload`, `systemd` units, `cron`, shell histories.
  - **macOS:** `mac_apt`, `APOLLO`, `osxcollector`, `KnowledgeC.db`, `TCC.db`, `FSEvents`, Unified Logs (`log show`), `plutil`/`defaults`/`xattr`.
- **Super-timeline & fleet query:** `Plaso` (`log2timeline`/`psteal`) -> `Timesketch` (or `csvkit`/`qsv`/`jq` CLI filtering), `Velociraptor`, `osquery`.
- **Additional database formats:** `mdb-tools` (`mdb-tables`, `mdb-export` for MS Access `.mdb`/`.accdb`), `esedbexport` / `libesedb` (Windows ESE databases like `WebCacheV01.dat`, `SRUDB.dat`, `NTDS.dit`).
