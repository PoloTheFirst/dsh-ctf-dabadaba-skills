<p align="center"><img src="../assets/icon-180.png" width="44" height="44" alt="DSH CTF Dabadaba Skills icon"></p>

<h1 align="center">Comprehensive CTF Tool Catalog (<code>v1.8.3</code>)</h1>

<p align="center"><a href="../README.md">DSH CTF Dabadaba Skills</a> · <a href="README.md">Guides</a> · <a href="STATUS.md">Release guide</a> · <a href="VERSIONS.md">Versions</a></p>

Master index of **400+ CLI, desktop, Windows-on-Linux, niche-platform, scientific, live-ops, and online web CTF tools** integrated across all **23 skills** in `dsh-ctf-dabadaba-skills`—synthesized from the CTF Tooling Atlas, Kali Linux (`kali-linux-everything`), Ehekatl CTF Tools, `awesome-ctf`, `ctf-wiki`, `DSH-CTF-Mode`, and 2025–2026 competition archives.

---

## 1. Domain Tool Matrix (Mapped to All 23 Skills)

| Skill | Core Linux / Kali CLI & Libraries | Windows-on-Linux / Native Windows | Niche, Specialized & Online Web Tools |
| :--- | :--- | :--- | :--- |
| **`ctf-triage`** | `file`, `TrID`, `sha256sum`, `strings`, `7z`, `tar`, `cabextract`, `innoextract`, `diff`, `xxd`, `ImHex`, `Kaitai Struct`, `fq`, `Hachoir`/`Construct`, `jq` | PowerShell `Get-FileHash`, `7-Zip` | **CyberChef**, **HexEd.it**, Artifact Matrix (`references/artifact-selection-matrix.md`), Online Index (`references/online-tools-index.md`) |
| **`ctf-crypto`** | `SageMath`, `PARI/GP`, `flatter`, `fpylll`, `NTL`, `RsaCtfTool`, `rsatool`, `ecm`, `cado-nfs`, `yafu`, `msieve`, `pycryptodome`, `gmpy2`, `sympy`, `z3`, `cvc5`, `PySAT`/`CaDiCaL`/`MiniZinc`/`clingo`, `galois`, `py_ecc`, `ecdsa`, `openssl`, `sslyze`/`tlsfuzzer`, `ssh-audit`, `pgpdump`/`step`/`keytool`, `hashcat`, `john`/`*2john`, `haiti`, `xortool`, `bkcrack`, `hashpump`, `fastcoll`/`md5collgen`, `reveng`/`pycrc`, `randcrack`, `Dieharder`/`PractRand`, `liboqs`, `circom`/`snarkjs`/`gnark`/`halo2`/`noir`, `ssss`/`MP-SPDZ`, `crypto_triage.py` | `hashcat` (GPU), `openssl`, Python 3 venv | **Magma**, **CyberChef**, **dCode**, **FactorDB**, **Alpertron ECM**, **CrypTool**, `py-enigma`/`Tunny`, **quipqiup**, **Nutrimatic**, **OneLook**, **CrackStation** |
| **`ctf-forensics`** | `Volatility 3`, `MemProcFS`, `Rekall`, `bulk_extractor`, `dcfldd`/`dc3dd`/`ddrescue`, `guymager`, `Sleuth Kit`, `Autopsy`, `PhotoRec`/`TestDisk`, `foremost`/`scalpel`, `ewfmount`/`afflib`, `ntfsundelete`/`ext4magic`/`fatcat`/`apfs-fuse`/`libvshadow`, `dislocker`, `guestfish`, `binwalk`, `unblob`, `qpdf`/`peepdf`/`pdfcpu`/`Origami`/`pdf-parser`/`mutool`, `sqlite3`, `mdb-tools`, `esedbexport`, `oletools`/`XLMMacroDeobfuscator`/`pcodedmp`/`msoffcrypto-tool`, `readpst`, `plaso`/`Timesketch`, `Velociraptor`/`osquery`, `git-dumper`, `artifact_triage.py` | **Eric Zimmerman suite** (`MFTECmd`, `PECmd`, `LECmd`, `JLECmd`, `RBCmd`, `ShellBagsExplorer`, `AmcacheParser`, `AppCompatCacheParser`, `SRUMECmd`, `WxTCmd`, `EvtxECmd`, `RECmd`, `KAPE`, `Timeline Explorer`), `Chainsaw`, `Hayabusa`, `Zircolite`/`Sigma`, `DeepBlueCLI`, `Sysinternals`, `Hindsight` | `mac_apt`/`APOLLO` (`KnowledgeC.db`/`TCC.db`), **NCViewer** (3D `.gcode`), `Blender`/`trimesh` (`.stl`) |
| **`ctf-network`** | `capinfos`, `Wireshark`, `tshark`, `dumpcap`, `editcap`/`mergecap`/`reordercap`/`text2pcap`, `scapy`, `dpkt`, `pyshark`, `Zeek`, `Suricata`/`Snort`, `ntopng`, `tcpflow`, `ngrep`, `aircrack-ng`, `hcxpcapngtool`, `SIPp`/RTP, `Ubertooth`/`btlejack`, `nmap NSE`, `pymodbus`/`mbtget`, `BAC0`, `snmpwalk`, `opendnp3`, `libiec61850`, `cpppo`, `pcap_triage.py` | `Wireshark`, `NetworkMiner`, `BruteShark`, `USBPcap` | `Xplico`, `Arkime`, `PCAPdroid`, **PacketTotal**, **A-Packet**, ICS/SCADA (Modbus/S7/BACnet/DNP3) |
| **`ctf-stego`** | `ExifTool`, `ImageMagick`, `pngcheck`, `PCRT`, `apngdis`, `zsteg`, `stegsolve`, `Stegdetect`/`StegExpose`, `steghide`, `stegseek`, `outguess`, `jphide`, `openstego`, `F5`, `Audacity`, `Sonic Visualiser`, `Spek`/`Baudline`, `sox`, `FFmpeg`/`ffprobe`, `mkvtoolnix`/`mp4box`/`AtomicParsley`, `wavsteg`/`mp3stego`, `multimon-ng`, `fldigi`/`QSSTV`/`RX-SSTV`, `minimodem`, `snow`, `zwsp-steg`/`StegCloak`, `confusable_homoglyphs`, `Tesseract`, `zbarimg`/`pyzbar`/`dmtxread` | `Stegsolve`, `DeepSound`, `Coagula`, `SilentEye` | **AperiSolve**, **StegOnline**, **FotoForensics**, **Forensically**, `Ghiro`/`Sherloq`, **QRazyBox**, `ZXing`/`PDF417` |
| **`ctf-reverse`** | `Ghidra` (`analyzeHeadless`/`pyghidra`/`GhidraMCP`/`ghidra-firmware-utils`), `IDA` (`ida-pro-mcp`/`LazyIDA`/`Keypatch`/`FindCrypt`/`flare-ida`), `Binary Ninja` (`binaryninja-mcp`), `Hopper`, `RetDec`/`Snowman`, `Radare2`/`Rizin`/`Cutter` (`r2ghidra`/`r2pipe`/`r2frida`), `ghidriff`, `objdump`, `readelf`, `llvm-dwarfdump`, `GDB`/`LLDB`, `Frida`, `DynamoRIO`/`Intel Pin`, `angr`, `Triton`, `Unicorn`, `Qiling`, `UPX`, `diec`, `FLOSS`, `capa`, `GoReSym`, `rustfilt`, `swift-demangle`, `pycdc`/`xdis`/`pycdas`, `WABT`, `CFR`/`Procyon`/`Fernflower`/`Recaf`/`Bytecode Viewer`, `beam_lib`, `unluac`, `binary_triage.py` | `wine`/`winedbg`, `Speakeasy`, `Qiling`, `PE-bear`/`CFF Explorer`/`pestudio`/`Dependencies`, `ILSpy`/`dnSpyEx`/`dotPeek`/`dnlib`/`AsmResolver`/`NETReactorSlayer`/`de4dot`, `x64dbg`/`WinDbg`, `IDR`/`DeDe`, `VB Decompiler`, `Exe2Aut` | `Hercules`/`z390`/`GnuCOBOL`/`x3270`/`Zowe` (Mainframe/EBCDIC), `VICE`/`DOSBox`/`Hatari`/`FS-UAE`/`SimH`/`ca65`/`z80dasm` (Retro 8-bit), **Dogbolt**, **Godbolt**, **PyLingual** |
| **`ctf-mobile`** | `JADX`, `apktool`, `baksmali`/`smali`, `dex2jar`, `androguard`, `aapt2`, `bundletool`, `apksigner`/`uber-apk-signer`, `MobSF`, `adb`, `scrcpy`, `Waydroid`, `apk-mitm`, `Frida`, `objection`, `Blutter`/`reFlutter`/`Doldrums`, `hermes-dec`, `libimobiledevice`/`ideviceinstaller`/`ios-deploy`, `class-dump`/`jtool2` | Android Studio emulator / `Genymotion` | `Il2CppDumper`, `Cpp2IL`, `Cordova`/`Capacitor`, `Xamarin`, **OWASP MASTG** |
| **`ctf-game-vm`** | `GhidraBoy`/`ghidra-gba`/`GhidraSwitch`/`ghidra-emotionengine`/`GhidraOrbis`/`ghidra-xbe`, `mgbdis`, `PyBoy`, `SameBoy`, `mGBA`/`VBA-M`/`BizHawk`, `Mesen`/`FCEUX`/`Snes9x`, `Mupen64Plus`, `DeSmuME`/`melonDS`/`Citra`, `Ryujinx`/`hactool`, `DuckStation`/`PCSX2`/`RPCS3`/`PPSSPP`, `Xenia`, `Flycast`, `MAME`, `RetroArch`, `AssetRipper`/`UABE`/`Il2CppDumper`/`Cpp2IL`, `gdsdecomp`, `unrpa`, `UndertaleModTool`, `JPEXS`/`Ruffle`, `@electron/asar`, `nbtlib`, `spirv-dis`, `p8tool`, `z3` | `BGB`, `Project64`, `PKHeX`, `Cheat Engine`, `Wolf RPG` | Game Boy `.gb`/`.gbc` (SM83), console save checksums (`BizHawk Lua`), **GBDev/Pan Docs**, **NESdev**, **TurboWarp**, `KiriKiri`, custom VMs |
| **`ctf-pwn`** | `readelf`, `size`, `pahole`, `checksec`, `pwntools`, `GDB` (`pwndbg`/`gef`), `LLDB`, `how2heap`, `heap-viewer`/`villoc`, `Valgrind`, `ASan`/`UBSan`/`MSan`/`TSan`, `rr`, `patchelf`, `pwninit`, `glibc-all-in-one`, `ROPgadget`, `ropper`, `rp++`, `one_gadget`, `seccomp-tools`, `qemu-system`/`extract-vmlinux`, `drgn`/`crash`/`KASAN`/`syzkaller`, `d8` (V8)/`Turbolizer`/`Fuzzilli`/`Domato`, `otool`/`codesign`/`jtool2`, `AFL++`/`libFuzzer`/`honggfuzz`/`boofuzz`/`radamsa`/`atheris`/`cargo-fuzz`/`go-fuzz`/`Jazzer`/`KLEE`/`S2E` | `wine`/`winedbg`, `x64dbg`/`WinDbg`/`TTD`, `PE-bear` | **`libc.rip`**, **Turbolizer**, **Compiler Explorer** |
| **`ctf-web`** | `Browser DevTools`, `HAR`, `curl`, `httpie`/`xh`, `jq`, `Burp Suite`, `OWASP ZAP`, `Caido`, `mitmproxy`, `HTTP Toolkit`, `ffuf`, `feroxbuster`, `gobuster`, `dirsearch`/`wfuzz`, `arjun`/`x8`/`paramspider`, `katana`/`hakrawler`/`gospider`, `waybackurls`/`gau`/`waymore`, `LinkFinder`/`SecretFinder`, `httpx`, `nuclei`, `gf`/`unfurl`/`qsreplace`/`anew`/`uro`, `Semgrep`/`CodeQL`/`ast-grep`, `Playwright`/`Puppeteer`, `source-map-explorer`, `webcrack`, `git-dumper`, `testssl.sh` | `Charles`, `Fiddler`, `Postman`/`Insomnia`/`Bruno` | **Webhook.site**, **Interactsh**, **CSP Evaluator**, **SSL Labs**, **RegEx101**, **SecLists**, **FuzzDB**, **Assetnote**, **PortSwigger Academy**, **HackTricks** |
| **`ctf-api`** | `curl`, `xh`, `jq`, `kiterunner`, `schemathesis`/`RESTler`, `grpcurl`, `evans`, `protoc --decode_raw`, `blackboxprotobuf`, `inql`, `clairvoyance`, `graphw00f`, `graphql-voyager`, `websocat`, `wscat`, `mitmproxy`, `jwt_tool`, `flask-unsign`, `jwt_inspect.py` | `Postman`, `Insomnia`, `Bruno`, `Hoppscotch` | **`jwt.io`**, **`samltool.com`**, **Swagger UI**, **Apollo Sandbox**, **Webhook.site** |
| **`ctf-osint`** | `dig`/`drill`, `whois`, `theHarvester`, `Sherlock`, `Maigret`, `Blackbird`, `social-analyzer`, `Holehe`/`Epieos`/`GHunt`, `PhoneInfoga`, `ExifTool`, `QGIS`, `yt-dlp`, `ffmpeg`, `Whisper`, `Tesseract`, `isbnlib`/`python-stdnum`/`schwifty`, `git log` | Cross-platform (`Hunchly`/`Obsidian`) | **Wayback**, **RDAP**, **`crt.sh`**, **Shodan**, **Censys**, **FOFA**, **ZoomEye**, **Netlas**, **BinaryEdge**, **GreyNoise**, **SecurityTrails**, **AlienVault OTX**, **Robtex**, **Google Lens**, **Yandex**, **OSM**, **Overpass**, **Mapillary**, **KartaView**, **Wikimapia**, **Sentinel Hub**, **EO Browser**, **NASA Worldview**, **SunCalc**, **PeakVisor**, **InVID**, **Bellingcat**, **Shazam**/**MusicBrainz**/**OpenLibrary**/**ISBNdb**/**WorldCat**/**Crossref**, **Arkham**/**MetaSleuth**/**revoke.cash** |
| **`ctf-malware`** | `file`, `sha256sum`, `ssdeep`/`tlsh`, `ClamAV`, `diec`, `pefile`, `lief`, `manalyze`, `FLOSS`, `capa`, `oletools` (`olevba`/`oledump`/`mraptor`/`oletimes`), `pcodedmp`, `XLMMacroDeobfuscator`, `msoffcrypto-tool`, `pdfid`/`pdf-parser`, `PSDecode`, `ilspycmd`/`de4dot`, `webcrack`, `binref`, `Speakeasy`, `Qiling`, `CAPE`/`Cuckoo`, `INetSim`, `YARA`/`yara-x` | `Scylla`, `PE-sieve`, `hollows_hunter`, `Noriben`, `FakeNet-NG`, `ProcMon`, `OffVis`, `x64dbg` | **VirusTotal**, **MalwareBazaar**, **URLScan.io**, **Tria.ge**, **Joe Sandbox**, **Hybrid Analysis**, **Intezer**, **UnpacMe** |
| **`ctf-misc`** | `7z`, `tar`, `ZipInfo`, `diff`, `ImHex`, `Kaitai Struct`, `fq`, `fontTools` (`ttx`), `mido`, `CyberChef CLI`, `ciphey`, `BaseCrack`, `pywhat`, `isbnlib`/`python-stdnum`/`schwifty`, `zbarimg`/`pyzbar`, `dmtxread`, `Tesseract`, `cfunge`/`npiet`, `z3`/`cvc5`/`OR-Tools`/`MiniZinc`/`PySAT`/`Prolog`/`clingo`/`PuLP`/`cvxpy`/`python-constraint`, `seccomp-tools`, `decode_chain.py` | Cross-platform Python 3 | **CyberChef**, **dCode**, **QRazyBox**, **tio.run**, **esolangs.org**, **OEIS**, **WolframAlpha**, **OpenLibrary**/**ISBNdb**/**WorldCat**, **GTFOBins**/**LOLBAS** (reference) |
| **`ctf-ppc`** | `PyPy3`, `g++`/`clang++`, `rustc`/`cargo`, `go`, `numpy`/`scipy`/`numba`/`Cython`, `sortedcontainers`, `bitarray`, `pandas`, `networkx`/`igraph`/`graph-tool`, `OR-Tools`, `PuLP`/`cvxpy`/`SCIP`, `MiniZinc`, `PySAT`, `hyperfine`, `perf`/`callgrind`/`py-spy`, `parallel` | Cross-platform compilers & Python | **Rosetta Code**, **tio.run**, offline precomputation & differential stress testing |
| **`ctf-science`** | `Qiskit`/`Qiskit Aer`, `Cirq`, `PennyLane`, `QuTiP`, `pytket`, `stim`, `OpenQASM`, `Biopython`, `pysam`, `seqkit`, `samtools`/`bcftools`, `bwa`/`minimap2`, `BLAST`/`HMMER`, `MAFFT`/`IQ-TREE`, `RDKit`, `Open Babel`, `PyMOL`, `ASE`/`pymatgen`, `Astropy`/`SunPy`/`healpy`, `SAOImage DS9`/`cfitsio`, `Skyfield`/`Stellarium`, `ROOT`/`uproot`, `pydicom`/`DCMTK`/`Orthanc`, `nibabel` | Cross-platform Python / viewers | **PubChem**, **ChEMBL**, **IGV**, **HAPI FHIR**, **BIDS** |
| **`ctf-live`** | `Docker`/`Kubernetes`/`Ansible`, `git`, `tmux`, `tcpdump`/`tshark`, `Zeek`, `Suricata`, `Wazuh`, `Fail2ban`, `auditd`, `osquery`, `Velociraptor`, `Prometheus`/`Grafana`/`Loki`, `parallel` | Cross-platform ops & dashboards | `CTFd`, `rCTF`, `kCTF`, `FAUST`, `ENOWARS`, `saarCTF`, `ctf-gameserver`, `pwnboard` |
| **`ctf-writeup`** | `sha256sum`/`hashdeep`, `git`, `script`/`asciinema`, `pytest`/`bats`, `jq`, `age`/`gpg` | `Obsidian`, `Joplin`, `CherryTree`, `KeePassXC` | 10-section writeup template, second-path verification, flag redaction & disclosure rules |
| **`ctf-ai-ml`** | `PyTorch`/`TensorFlow`/`JAX`, `safetensors`, `onnx`/`onnxruntime`/`TensorRT`/`OpenVINO`, `pickletools`, `fickling`, `modelscan`, `h5py`, `llama.cpp`/`gguf`/`Ollama`/`vLLM`, `numpy`/`scipy`/`scikit-learn`, `ART`/`Foolbox`/`CleverHans`/`TextAttack`, `SHAP`/`LIME`/`Captum`, `garak`/`pyrit`/`promptfoo`/`Counterfit`, `Rebuff`/`llm-guard`/`NeMo Guardrails`, `LangChain`/`LlamaIndex`, `tiktoken`, `jq`/`nbconvert`, `gVisor`/`Firecracker` | Cross-platform Python 3 / `LM Studio` | **Netron (`netron.app`)**, **Tiktokenizer**, **OWASP LLM Top 10**, **MITRE ATLAS** |
| **`ctf-blockchain`** | `Foundry` (`forge`/`cast`/`anvil`/`chisel`), `Hardhat`/`Truffle`/`Ganache`/`Brownie`/`Ape`, `solc`/`vyper`, `Slither`, `Aderyn`, `4naly3er`, `Mythril`, `Oyente`/`Securify`, `Halmos`, `hevm`, `Echidna`, `Medusa`, `Heimdall-rs`, `web3.py`/`ethers`/`viem`, `solana-cli`/`Anchor`/`Bankrun`, `aptos`/`sui`/`Move Prover`, `cosmwasm`, `near-cli`, `substrate`, `toncli`, `scarb`/`starkli`, `zksync-cli`, `bitcoin-cli`/`Electrum`/`bitcoinlib` | Cross-platform | **Etherscan**, **Dedaub**, **Tenderly**, **Phalcon**, **OpenChain**, **Remix IDE**, **Solana Playground**, **mempool.space**, **OXT**, **SWC Registry**, **Solodit**, **Ethernaut**, **Damn Vulnerable DeFi** |
| **`ctf-hardware`** | `unblob`, `binwalk`, `firmware-mod-kit`, `unsquashfs`/`sasquatch`/`ubi_reader`/`jefferson`, `UEFITool`/`UEFIExtract`/`chipsec`/`ME_Cleaner`/`ifdtool`/`EDK2`/`coreboot`, `EMBA`/`FACT`/`FirmAE`, `QEMU`, `sigrok-cli`/`PulseView`, `can-utils`/`SocketCAN`/`python-can`/`udsoncan`/`SavvyCAN`/`Caring Caribou`, `inspectrum`/`URH`/`GnuRadio`/`gqrx`/`sdr++`/`rtl_433`, `SatDump`/`gpredict`/`gnss-sdr`/`Skyfield`, `iverilog`/`verilator`/`gtkwave`/`yosys`/`nextpnr`/`LiteX`/`Logisim`/`Digital`, `ngspice`, `Proxmark3`/`libnfc`/`nfcpy`/`mfoc`/`GlobalPlatformPro`/`Cardpeek`/`pyemv`/`SIMtrace`, `OpenOCD`/`esptool`/`flashrom`/`Bus Pirate`, `ChipWhisperer` | `Saleae Logic 2`, `PulseView`, `SavvyCAN`, `Vivado`/`Quartus`, `Proxmark3` | `Flipper Zero`, `ChameleonMini`, `TLE`/`APRS`/`ADS-B` telemetry |
| **`ctf-cloud`** | `docker`/`podman`, `dive`, `skopeo`, `umoci`, `crane`, `trivy`, `grype`, `syft`, `hadolint`, `docker-bench-security`, `kubectl`, `k9s`/`kubectx`/`stern`, `kind`/`k3s`, `kube-bench`/`kube-hunter`/`kubeaudit`, `checkov`/`tfsec`, `ScoutSuite`/`Prowler`, `CloudMapper`/`PMapper`/`enumerate-iam`, `Steampipe`/`CloudQuery`, `AzureHound`/`ROADTools`/`Stormspotter`, `S3Scanner`/`CloudEnum`/`GCPBucketBrute`, `aws`/`gcloud`/`az`, `helm`, `BloodHound`, `Impacket`, `NetExec`, `enum4linux-ng`, `ldapsearch`, `Certipy` | `SharpHound`, `ADExplorer`, `PingCastle`, `Purple Knight` | Cloud console policy simulators & OCI registry APIs |
| **`ctf-jail`** | `python3` (`ast`, `sys.audit` hooks), `seccomp-tools`, `strace`/`ltrace`, `capsh`/`getcap`, `bwrap`/`nsjail`/`firejail`, `docker inspect`/`podman`, `ldd`, GTFOBins lookups, `jail_static_matrix.py` | AppContainer and Job Object probes, LOLBAS lookups | **GTFOBins**, **LOLBAS**, `seccomp-tools dump`, AST explorers |

**Bundled helper scripts (16):** `jwt_inspect.py` (`ctf-api`), `crypto_triage.py`, `der_ec.py` (`ctf-crypto`), `artifact_triage.py` (`ctf-forensics`), `jail_static_matrix.py`, `payload_shape.py` (`ctf-jail`), `patch_check.py` (`ctf-live`), `decode_chain.py`, `pickle_forge.py` (`ctf-misc`), `pcap_triage.py` (`ctf-network`), `pwn_scaffold.py` (`ctf-pwn`), `binary_triage.py`, `vm_recover.py` (`ctf-reverse`), `science_probe.py` (`ctf-science`), `flag_ledger.py`, `writeup_check.py` (`ctf-writeup`).

### 1.1 Jail / Sandbox Depth Payload (`ctf-jail`)

| Reference / Helper | Purpose |
| :--- | :--- |
| `references/jail-taxonomy-and-primitives.md` | Interpreter, builtins-allowlist, seccomp, and container jail families with their primitive vocabulary |
| `references/python-jail-escape-patterns.md` | Attribute chains, `__subclasses__` walks, format-string and audit-hook escape patterns with static checks |
| `references/sandbox-audit-checklist.md` | Capability, namespace, and policy audit checklist plus evidence capture for writeups |
| `scripts/jail_static_matrix.py` | Stdlib AST scan of blocked names, reachable imports, and attribute chains read from a path or stdin |

---

## 2. Quick Environment Provisioning & Smoke Test

### Base Image Smoke-Test Script (Atlas Appendix B.6)

Run after provisioning a CTF workstation or container to verify installed CLI binaries and Python packages:

```bash
#!/usr/bin/env bash
set -u
missing=0
for t in git python3 pipx node npm go cargo ruby java gdb r2 ghidraRun \
         nmap tshark tcpdump binwalk exiftool ffmpeg sox sqlite3 \
         openssl hashcat john steghide zsteg; do
  if command -v "$t" >/dev/null 2>&1; then
    printf 'ok   %s\n' "$t"
  else
    printf 'MISS %s\n' "$t"
    missing=$((missing + 1))
  fi
done
python3 - <<'PY'
for m in ("pwn", "z3", "requests", "scapy", "impacket", "volatility3", "frida", "web3"):
    try:
        __import__(m)
        print("ok   py:" + m)
    except Exception as exc:
        print("MISS py:" + m + " " + repr(exc))
PY
printf 'missing=%d\n' "$missing"
```

### Kali Linux / Arch Linux / Python Virtual Environment

```bash
# Kali Linux metapackages
sudo apt update && sudo apt install -y \
  kali-tools-crypto-stego kali-tools-forensics kali-tools-reverse-engineering \
  kali-tools-web kali-tools-wireless kali-tools-passwords

# Arch Linux / CachyOS baseline
sudo pacman -S --needed \
  python gdb lldb valgrind binutils dwarves radare2 rizin wireshark-cli sleuthkit \
  testdisk binwalk foremost qpdf poppler perl-image-exiftool imagemagick sox ffmpeg \
  steghide zbar tesseract 7zip sqlite ffuf curl jq bind whois sigrok-cli squashfs-tools \
  iverilog gtkwave yosys spirv-tools hashcat john yara wine dive trivy skopeo kubectl

# Python CTF virtual environment (uv or venv)
python3 -m venv ~/.venvs/ctf && source ~/.venvs/ctf/bin/activate
pip install \
  pycryptodome sympy gmpy2 z3-solver galois ecdsa pwntools angr unicorn capstone lief \
  pefile volatility3 scapy dpkt oletools regipy fonttools mido nbtlib pyboy \
  isbnlib python-stdnum ortools pulp safetensors onnx onnxruntime fickling \
  modelscan garak slither-analyzer unblob biopython astropy qiskit rdkit pydicom
```
