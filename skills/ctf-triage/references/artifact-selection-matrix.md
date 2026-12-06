# Artifact-to-Tool Selection Matrix, 15-Minute Flow & Safety Policy

## 1. Universal First-15-Minutes Triage Flow

| Minute | Action | Expected Output |
| :--- | :--- | :--- |
| **0–2** | Read challenge statement, rules, hints, flag format, and rate limits. | Scope & success criteria |
| **2–4** | Copy artifacts into a working dir; compute `sha256sum`; record provenance. | Immutable evidence ledger |
| **4–6** | Run `file`, `TrID`, `strings -a`, `xxd -l 64`, `binwalk`/`unblob`, `Kaitai Struct`/`fq`. | Artifact class & target skill |
| **6–8** | Identify runtime/environment: URL, port, mitigations, container/VM, cloud/chain. | Attack-surface summary |
| **8–10** | Run non-destructive metadata/header/listing inspection (`exiftool`, `capinfos`, `7z l`). | Baseline observations |
| **10–12** | Form one falsifiable hypothesis and pick the cheapest reversible verification command. | Hypothesis & test plan |
| **12–15** | Execute test, record verbatim output, and decide: drill down, pivot, or hand off. | Confirmed fact or dead end |

## 2. Artifact-to-Tool Selection Matrix

| Artifact / Observation | Cheap First Checks | Primary Tool Stack | Skill |
| :--- | :--- | :--- | :--- |
| Unknown binary/blob | `file`, `TrID`, `binwalk`, `strings`, `xxd` | `unblob`, `foremost`, `7z`, `ImHex`, `Kaitai Struct`, `fq` | `ctf-reverse` / `ctf-misc` |
| ELF / PE / Mach-O binary | `file`, `checksec`, `readelf`, `otool`, `DIE` | `pwntools`, `GDB`/`pwndbg`, `x64dbg`/`WinDbg`, `LLDB`, `Ghidra` | `ctf-pwn` / `ctf-reverse` |
| `.NET` / Java JAR / `.pyc` / WASM | `file`, `jar tf`, `wasm-objdump`, `strings` | `ILSpy`/`dnSpy`, `jadx`/`CFR`/`Recaf`, `pycdc`/`xdis`, `WABT` | `ctf-reverse` |
| Firmware `.bin` / UEFI image | `binwalk`, `unblob`, `UEFITool`, entropy | `firmware-mod-kit`, `jefferson`, `UEFIExtract`, `chipsec`, `Ghidra` | `ctf-hardware` |
| Disk image (raw/E01/VMDK/qcow2) | `file`, `mmls`, `ewfinfo`, `fdisk` | `Sleuth Kit`, `Autopsy`, `libewf`, `qemu-nbd`, `ddrescue` | `ctf-forensics` |
| Memory dump (`.raw`/`.dmp`/hiber) | `file`, `vol -f <img\> windows.info` | `Volatility 3`, `MemProcFS`, `Rekall`, `bulk_extractor` | `ctf-forensics` |
| Windows Registry / EVTX / MFT | `file`, `evtx_dump`, `regipy` | `Eric Zimmerman suite` (`EvtxECmd`/`MFTECmd`/`PECmd`), `Chainsaw`, `Hayabusa` | `ctf-forensics` |
| Linux / macOS logs / SQLite | `journalctl`, `sqlite3 .tables`, `plutil` | `plaso`/`log2timeline`, `Timesketch`, `mac_apt`, `APOLLO`, `Hindsight` | `ctf-forensics` |
| `.pcap`/`.pcapng` / NetFlow / ICS | `pcap_triage.py`, `capinfos`, `tshark -z io,phs` | `Wireshark`/`tshark`, `Zeek`, `Scapy`/`dpkt`, `NetworkMiner`, `pymodbus` | `ctf-network` |
| Image / Audio / Video / Unicode | `exiftool`, `pngcheck`, `ffprobe`, `sox stats` | `zsteg`, `StegSolve`, `AperiSolve`, `steghide`, `Audacity`, `ffmpeg`, `snow` | `ctf-stego` |
| PDF / Office / Archive / Git | `pdfinfo`, `olevba`, `7z l`, `git fsck` | `qpdf`, `peepdf`, `oletools`, `msoffcrypto-tool`, `bkcrack`, `gitleaks` | `ctf-forensics` |
| `.apk` / `.aab` / `.ipa` | `file`, `unzip -l`, `apktool`, `aapt2` | `jadx`, `apktool`, `MobSF`, `Frida`, `objection`, `class-dump` | `ctf-mobile` |
| `.gb`/`.gbc`/GBA/NES/NDS/PSX/Switch | `file`, ROM header checksum, `strings` | `SameBoy`/`mGBA`/`PyBoy`/`BizHawk`, `GhidraBoy`, `AssetRipper`, `Il2CppDumper` | `ctf-game-vm` |
| EVM / Solana / Move / Bitcoin | `cast`, block explorer, trace | `Foundry`, `Slither`/`Halmos`, `solana-cli`/`Anchor`, `bitcoinlib` | `ctf-blockchain` |
| Docker/OCI / K8s / Terraform / AD | `docker inspect`, `kubectl auth can-i`, `jq` | `dive`/`trivy`/`syft`, `kubeaudit`, `ScoutSuite`, `BloodHound`, `Impacket` | `ctf-cloud` |
| `.pt`/`.onnx`/`.gguf`/`.safetensors`/`.ipynb` | `file`, `Netron`, `jq`, `strings` | `ONNX Runtime`, `llama.cpp`, `Promptfoo`, `Garak`, `PyRIT`, `ART` | `ctf-ai-ml` |
| `.qasm` / FASTA / PDB / FITS / DICOM | `file`, `head`, `seqkit`, `dcmdump` | `Qiskit`/`stim`, `Biopython`/`samtools`, `RDKit`, `Astropy`/`uproot`, `pydicom` | `ctf-science` |
| SDR IQ / VCD / CAN / RFID dump | `file`, `inspectrum`, `candump`, `proxmark3` | `GNU Radio`, `URH`, `PulseView`/`sigrok`, `SavvyCAN`, `libnfc`, `SatDump` | `ctf-hardware` |
| Mainframe / COBOL / Esolang / ISBN | `file`, EBCDIC/syntax/check-digit check | `Hercules`/`GnuCOBOL`/`x3270`, `tio.run`, `isbnlib`/`python-stdnum`, `zbarimg` | `ctf-misc` / `ctf-reverse` |
| JWT / GraphQL / OpenAPI / WS | `jwt_inspect.py`, introspection, `curl -i` | `Burp`/`OWASP ZAP`/`Caido`, `ffuf`, `schemathesis`, `grpcurl`, `websocat` | `ctf-api` / `ctf-web` |
| Photo / Handle / Domain / Email | `exiftool`, `dig`, `whois`, `crt.sh` | `Google Lens`/`Yandex`, `OSM`/`Overpass`/`SunCalc`, `Sherlock`, `Wayback` | `ctf-osint` |
| Large algorithmic input / live A&D | Read limits / SLA rules first | `PyPy3`/`C++`/`OR-Tools`/`hyperfine`; `Prometheus`/`Suricata`/`git` | `ctf-ppc` / `ctf-live` |

## 3. Scope, Containment & Flag Handling Policy

- **Authorization:** Operate strictly against challenge environments provided by the event or systems with written authorization; never target event infrastructure, scoreboards, or other teams.
- **Containment:** Run unknown binaries, model checkpoints (`pickle`/`torch.load`), and suspicious documents only inside disposable VMs/containers with no host secrets, clipboard sharing, or unauthorized network routes. Never transmit radio/RF/CAN/ICS signals outside shielded labs.
- **Immutability & Verification:** Never modify original artifacts; verify every candidate flag via a second independent check before submitting or recording in `ctf-writeup`.
