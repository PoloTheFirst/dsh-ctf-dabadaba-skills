# Android APK, Bytecode & WebAssembly Reversing

## Android APK / DEX

1. Unpack & inspect manifest and resources:
   ```bash
   apktool d app.apk -o apk_out
   jadx -d jadx_out app.apk
   ```
2. Separate **Java/Kotlin layer** (`AndroidManifest.xml`, exported activities/receivers, `res/values/strings.xml`, `assets/`) from **JNI native `.so` libraries** (`lib/arm64-v8a/*.so` or `lib/x86_64/*.so`).
3. Inspect `System.loadLibrary(...)` calls and `Java_<pkg>_<cls>_<method>` exports or `JNI_OnLoad` `RegisterNatives` tables.

## Bytecode & Virtual Targets

- **Python (`.pyc` / PyInstaller):** Inspect version header (`struct.unpack('<H', data[:2])`), extract archives with `pyinstxtractor`, and disassemble safely with `dis` (matching Python version) or `pycdc`.
- **WebAssembly (`.wasm`):** Convert to WAT via `wasm2wat module.wasm -o module.wat` or decompile to C-like pseudocode with `wasm2c` / Ghidra WASM plugin.
- **JVM (`.jar`/`.class`) & .NET (`.dll`/`.exe`):** Use `jadx`/`cfr` for JVM and `ilspycmd` for .NET IL.
- **Custom VMs:** Map the fetch-decode-execute dispatcher first, catalog opcodes/operand widths in a table, and write a clean Python disassembler before solving.
