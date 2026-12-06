# Dynamic Instrumentation (`Frida`, `ADB`) & Cross-Platform Frameworks

## Authorized Lab Dynamic Inspection

```bash
# Inspect device logs & installed package paths
adb logcat -d | grep -iE 'flag|ctf|exception'
adb shell pm path com.example.ctf

# Trace Java methods or native C exports cleanly with Frida
frida-trace -U -f com.example.ctf -j 'com.example.ctf.*!*'
frida-trace -U -f com.example.ctf -i 'open' -i 'strcmp'
```

- Use `objection -g com.example.ctf explore` for quick authorized lab inspection of Activities, Keystore entries, SQLite databases, and memory heaps.
- Record device ABI, Android API level, and Frida script hooks in your evidence ledger so observations stay reproducible.

## Cross-Platform Mobile Runtimes

| Framework | Signature Artifacts | Specialized Analysis Tools |
| :--- | :--- | :--- |
| **Unity (IL2CPP)** | `libil2cpp.so` + `assets/bin/Data/Managed/Metadata/global-metadata.dat` | `Il2CppDumper` → Ghidra/IDA script import (`ctf-game-vm`) |
| **Unity (Mono)** | `assets/bin/Data/Managed/Assembly-CSharp.dll` | `ilspycmd` / `ILSpy` / `dnSpy` |
| **Flutter (Dart AOT)** | `libflutter.so` + `libapp.so` | `blutter` / `reFlutter` + Ghidra ARM64 |
| **React Native / Hermes** | `assets/index.android.bundle` (`c6 1f bc 03` Hermes magic) | `hermes-dec` / `hbctool` / `js-beautify` |
| **Xamarin / MAUI (.NET)** | `assemblies/*.dll` or `assemblies.blob` | `xamarin-decompress` + `ilspycmd` |
| **iOS Native (ObjC/Swift)** | `Payload/<App>.app/<App>` (Mach-O) | `Ghidra`, `radare2`, `strings`, `nm`, `otool`/`llvm-objdump` |

## Extended Emulators, Interception & Cross-Platform Mobile Frameworks (Atlas)

- **Emulators & device control:** `scrcpy` (low-latency screen/input mirror), `Waydroid` (Linux container Android), `Genymotion`, and `apk-mitm` (lab network-security-config patching for TLS inspection with `mitmproxy`/`HTTP Toolkit`).
- **Cross-platform frameworks:**
  - **Flutter:** `Blutter`, `reFlutter`, and `Doldrums` to recover Dart snapshot symbols/classes before runtime hooking.
  - **Cordova / Capacitor:** Unpack `assets/www/` via `apktool`, deobfuscate JS via `webcrack`, and inspect WebView with Chrome DevTools.
  - **Xamarin:** Extract `.NET` DLLs from `assemblies/` and inspect in `ILSpy` / `dnSpy`.
