# Windows PE, Managed Runtimes & Specialized Language Reversing

## Analyzing Windows Applications (From Linux or Windows)

```bash
# Static PE inspection on Linux (imports, exports, sections, resources, TLS callbacks)
python3 -c "import pefile; pe=pefile.PE('app.exe'); print([s.Name.decode().strip('\x00') for s in pe.sections])"
objdump -p app.exe | grep -A 30 "DLL Name"
floss -n 6 app.exe

# Running / debugging Windows CTF binaries inside isolated Linux environments
WINEDEBUG=-all wine ./app.exe
winedbg --gdb ./app.exe              # attach gdb-compatible frontend
speakeasy -t app.exe -o report.json  # Windows user-mode API emulation without Wine/VM
```

- **TLS callbacks & anti-debug:** Check `IMAGE_DIRECTORY_ENTRY_TLS` (runs before `main`!) and `IsDebuggerPresent` / `NtQueryInformationProcess` / `PEB.BeingDebugged`.
- **Qiling emulation:** Emulate x86/x64 Windows PE binaries with a minimal Windows rootfs (`ql.os.set_api(...)`) when Wine cannot run custom syscalls or packers.
- **Native Windows GUI/CLI tools (when testing in a Windows VM):** `x64dbg`, `WinDbg`, `dnSpyEx`, `PE-bear`, `Detect It Easy` (`diec`), and `Process Monitor`.

## Managed Bytecode & Modern Compiled Languages

| Language / Runtime | Signature | Core Tools & Commands |
| :--- | :--- | :--- |
| **.NET (`C#`/`F#`/VB)** | PE with CLR/.NET header | `ilspycmd -o ./decompiled app.dll`, `ILSpy`, `dnSpyEx`, `de4dot` (deobfuscation), `monodis` |
| **Go (stripped ELF/PE)** | `.gopclntab` / `go.buildid` | `GoReSym -t -d -p binary`, `go tool objdump`, `redress` |
| **Rust** | `_ZN...` mangling, panic paths | `nm -C`, `rustfilt` / `c++filt`, Ghidra Rust signatures |
| **Python (`.pyc` / PyInstaller / Nuitka)** | `MEI` overlay or `.pyc` magic | `pyinstxtractor.py app.exe` → `pycdc target.pyc` (Python 3.9–3.13+), stdlib `dis` |
| **WebAssembly (`.wasm`)** | `\x00asm` magic | `WABT`: `wasm2wat mod.wasm -o mod.wat`, `wasm-decompile mod.wasm`, `wasm-objdump -x`, Ghidra WASM |
| **Java / Kotlin (`.jar`/`.class`)** | `CA FE BA BE` / ZIP | `cfr app.jar`, `jadx`, `javap -c -p MyClass.class` |
| **Elixir / Erlang (`.beam`)** | `FOR1...BEAM` | `erl` `beam_lib:chunks("mod.beam", [abstract_code, debug_info])` |
| **Lua / Luajit (`.luac`)** | `\x1bLua` / `\x1bLJ` | `unluac`, `luadec`, `ljd` |

## Extended PE, .NET, JVM, Python, Swift, Delphi, VB6 & AutoIt Tooling (Atlas)

- **PE inspection:** `PE-bear`, `CFF Explorer`, `pestudio`, `Dependencies` (`lucasg-deps`) for imports, resources, delay-loaded DLLs, and section anomalies.
- **.NET:** `dnlib`, `AsmResolver`, `Mono.Cecil`, `dotPeek`, `NETReactorSlayer`, `UnConfuserEx` alongside `ILSpy`/`dnSpyEx`/`de4dot`.
- **Java / JVM:** `Procyon`, `Fernflower`, `Recaf` (modern interactive bytecode editor/decompiler), and `Bytecode Viewer` (multi-decompiler comparison).
- **Python bytecode:** `xdis` / `pycdas` (disassembly across Python 2.7–3.13 opcodes) and **PyLingual** (modern Python 3.10–3.13 bytecode decompilation when `uncompyle6`/`decompyle3` fail).
- **Swift & niche Windows compilers:** `swift-demangle` (Swift ABI symbols), `IDR` / `DeDe` (Delphi forms & events), `VB Decompiler` / `P32Dasm` (VB6 P-code/native), and `Exe2Aut` / `myAut2Exe` (AutoIt compiled scripts).

## PyInstaller Cookie Version Gate

- **Read `pyver` first:** the cookie byte names the bytecode version; a 3.7 bundle will not decompile under a local 3.12 `dis`, and that is a tooling gap, not encryption.
- Trap: running `pyinstxtractor` plus `pycdc`, getting zero files, and concluding the bundle is packed.
- Fallback: walk the CArchive TOC, zlib-inflate the script entry, parse 3.7 marshal wordcode by hand, and scan the check function's constants.
- Verify: the recovered check re-derives the embedded target matrix exactly.
