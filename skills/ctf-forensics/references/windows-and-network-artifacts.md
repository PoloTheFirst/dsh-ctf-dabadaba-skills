# Windows and Network Artifacts

Use on a Windows image, a memory dump, or a packet capture where the question is *what happened and in what order*.

## Windows artifact map

| Artifact | Path | Answers |
| :--- | :--- | :--- |
| Registry hives | `Windows/System32/config/{SYSTEM,SOFTWARE,SAM}`, `Users/*/NTUSER.DAT`, `UsrClass.dat` | services, autoruns, USB history, user activity |
| EVTX | `Windows/System32/winevt/Logs/*.evtx` | logons (4624/4625), process creation (4688), service install (7045) |
| `$MFT` / `$UsnJrnl` | volume root, `$Extend/$UsnJrnl:$J` | file creation/deletion/rename with timestamps |
| Prefetch | `Windows/Prefetch/*.pf` | executed binaries, run counts, last run |
| Amcache / ShimCache | `Windows/AppCompat/Programs/Amcache.hve`, `SYSTEM` `AppCompatCache` | first-seen and executed paths |
| LNK / Jump Lists | `Users/*/AppData/Roaming/Microsoft/Windows/Recent`, `AutomaticDestinations` | files opened, volumes touched |
| SRUM | `Windows/System32/sru/SRUDB.dat` | per-app network and resource usage |
| Browser | `User Data/Default/{History,Cookies,Login Data}` | URLs, download origin, saved credentials |

Parsers: `EvtxECmd`, `Chainsaw`, `MFTECmd`, `PECmd`, `LECmd`, `JLECmd`, `RBCmd`, `AmcacheParser`, `SRUMECmd`, `regripper`,
`hivexsh`, `python-registry`. Keep the raw hive and write parsed output next to it, never over it.

## Timeline discipline

- Build one timeline (`plaso`, `mactime`, or a CSV of `timestamp, source, artifact, path, detail`) and **sort by
  time**, not by artifact.
- Treat timestamps as evidence with known weaknesses: NTFS `$STANDARD_INFORMATION` is user-settable, `$FILE_NAME` is
  less so; USN and EVTX are system-written. When two disagree, say which you trust and why.
- Corroborate every claim with two artifacts (execution -> prefetch *and* amcache; logon -> 4624 *and* SRUM).

## Memory

- `volatility3 -f dump.raw windows.pslist`, `pstree`, `cmdline`, `netscan`, `malfind`, `dlllist`, `handles`.
- Look for injected regions (`malfind`: `PAGE_EXECUTE_READWRITE` with an MZ header), hidden processes (pslist vs
  psscan), and network state that contradicts the log timeline.
- `strings -el` for UTF-16 secrets, `bulk_extractor` for URLs/emails, and carve process memory for the flag shape.

## Network forensics

```bash
capinfos capture.pcap; tshark -r capture.pcap -q -z io,phs
tshark -r capture.pcap -Y 'http.request' -T fields -e http.host -e http.request.uri | head
tshark -r capture.pcap -q -z follow,tcp,ascii,0
```

- **Reassembly:** `tcpflow` or `tshark --export-objects http,out`; check both directions and retransmissions before
  concluding a file is corrupt.
- **TLS:** with a `SSLKEYLOGFILE` or an RSA private key, `tshark -o tls.keylog_file:keys.log` decrypts; without one,
  look for a plaintext handshake, a downgrade, or a key in memory.
- **USB HID:** `tshark -r usb.pcap -T fields -e usb.capdata` then map the 8-byte reports to keystrokes (byte 0 =
  modifiers, bytes 2-7 = keycodes); `ctf-usb-keyboard-parser` style tables.
- **Covert channels:** ICMP payload sizes, DNS query names, TCP timestamp deltas, and packet ordering.

## Extraction patterns

- Carve unallocated space (`photorec`, `bulk_extractor`, `scalpel`); verify file signatures and lengths before
  trusting a carve.
- SQLite with a `-wal`/`-shm`: open the copy with the WAL beside it, then `PRAGMA integrity_check`; deleted rows often
  survive in free pages — `sqlite3 .recover` first.
- Archives inside images: `unblob`/`binwalk -e` with an offset log so the writeup can re-extract deterministically.

## Discipline

- Hash every artifact before parsing (`sha256sum`) and record tool versions; the writeup must be replayable.
- State the limits: a missing artifact is not proof of absence when the collection scope was partial.

Sources: topic coverage informed by SeaOf0/dsh-redteam-model `modes/ctf-solver/refs/ctf-forensics` (MIT); distilled,
shortened and rewritten for this repository's 150-line reference budget.
