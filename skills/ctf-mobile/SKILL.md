---
name: ctf-mobile
description: Reverses and audits Android APK/AAB/DEX/JNI, iOS IPA, and cross-platform (Flutter, React Native, Unity, Cordova, Xamarin) CTF apps using JADX, apktool, bundletool, MobSF, adb, scrcpy, Waydroid, Frida, objection, libimobiledevice, Blutter, reFlutter, and Il2CppDumper.
license: MIT
compatibility: python3 >= 3.10, jadx, apktool, aapt2 or apkanalyzer, bundletool, adb, frida; optional MobSF, scrcpy, waydroid, baksmali, smali, androguard, uber-apk-signer, apk-mitm, objection, libimobiledevice, class-dump, blutter, reFlutter, Il2CppDumper, ghidra, sqlite3.
metadata:
  category: mobile
  version: "1.4.0"
  upstream: "Cristallin2006/DSH-CTF-Mode, ljagiello/ctf-skills & CTF Tooling Atlas (MIT)"
---

# CTF Mobile Application Analysis (Android & iOS)

Separate managed bytecode (Java/Kotlin/Dart/C#), application resources/manifests, and native JNI/Mach-O libraries before analyzing validation logic. Cross-reference mobile security controls against **OWASP MASTG**.

## Step 1 — Unpack & Inspect Package Manifest

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

### Android (`.apk`, `.aab`, `.dex`)

```bash
aapt2 dump badging app.apk
aapt2 dump xmltree app.apk --file AndroidManifest.xml
jadx -d ./jadx_out app.apk
apktool d app.apk -o ./apktool_out
```

For `.aab` app bundles, extract universal APKs with `bundletool`; re-sign modified lab APKs cleanly with `apksigner` / `uber-apk-signer`.

### iOS (`.ipa`)

```bash
unzip app.ipa -d ./ipa_out
file ipa_out/Payload/*.app/*
plutil -p ipa_out/Payload/*.app/Info.plist 2>/dev/null || plistutil -i ipa_out/Payload/*.app/Info.plist
```

## Step 2 — Route by Mobile Scenario

| Scenario Signal | Primary Tools | Reference |
| :--- | :--- | :--- |
| Java/Kotlin DEX logic, obfuscated Smali, resources, `strings.xml`, `assets/`, automated scan | `jadx`, `apktool`, `baksmali`/`smali`, `androguard`, `bundletool`, `MobSF` | [references/android-dex-and-jni.md](references/android-dex-and-jni.md) |
| Native `lib/<abi>/*.so` JNI & iOS Mach-O binaries, entitlements | `Ghidra`, `Hopper`, `readelf`, `nm`, `otool`, `jtool2`, `class-dump`, `ctf-reverse` | [references/android-dex-and-jni.md](references/android-dex-and-jni.md) |
| Dynamic instrumentation, emulator/device triage & lab TLS inspection | `Frida`, `frida-trace`, `objection`, `adb`/`scrcpy`, `Waydroid`/`Genymotion`, `apk-mitm`, `libimobiledevice`/`ideviceinstaller`/`ios-deploy` | [references/dynamic-frida-and-frameworks.md](references/dynamic-frida-and-frameworks.md) |
| Cross-platform mobile: Flutter, React Native, Unity, Cordova/Capacitor, Xamarin | `Blutter`/`reFlutter`/`Doldrums`, `hermes-dec`/`webcrack`, `Il2CppDumper`/`Cpp2IL`, `ILSpy`/`dnSpy`, `ctf-game-vm` | [references/dynamic-frida-and-frameworks.md](references/dynamic-frida-and-frameworks.md) |

## Step 3 — Verification Rules

- Cross-check suspicious JADX decompiler simplifications against raw Smali (`apktool_out/smali*/`) whenever bitshifts, try/catch blocks, or reflection look broken.
- Verify backend APIs directly via `ctf-api` / `ctf-web` and confirm which ABI (`arm64-v8a` vs. `x86_64`) holds the actual native logic.

## References

- [references/android-dex-and-jni.md](references/android-dex-and-jni.md) — Manifest auditing, `MobSF`, DEX/Smali cross-checking, JNI symbol resolution, and iOS Mach-O/entitlement inspection.
- [references/dynamic-frida-and-frameworks.md](references/dynamic-frida-and-frameworks.md) — `Frida`/`objection`, `scrcpy`/`Waydroid`, `libimobiledevice`, and Flutter/React Native/Unity/Cordova/Xamarin workflows.
