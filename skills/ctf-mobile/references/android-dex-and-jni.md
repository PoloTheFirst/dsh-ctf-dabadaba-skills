# Android DEX, Manifest & JNI Native Reversing

## High-Yield Static Audit Targets

1. **`AndroidManifest.xml`:** Exported Activities, BroadcastReceivers, Services, ContentProviders, custom deep-link `intent-filter` schemes, `android:debuggable`, and `networkSecurityConfig`.
2. **Resources & Assets:** `res/values/strings.xml`, `res/raw/`, `assets/` (encrypted configs, SQLite DBs, embedded `.dex`/`.so`, Flutter/Unity bundles).
3. **App Local Storage (during live lab analysis):** `/data/data/<pkg>/shared_prefs/*.xml`, `databases/*.db` (inspect with `sqlite3 -readonly`, keeping `-wal`/`-shm` sidecars), and `files/`.

## JNI Native Boundary Mapping

- Locate native declarations in JADX (`public native boolean checkFlag(String s);`).
- Inspect exports in `lib/arm64-v8a/libnative.so`:
  ```bash
  readelf -Ws --dyn-syms lib/arm64-v8a/libnative.so | grep -E 'Java_|JNI_OnLoad'
  ```
- **Static registration:** Look for `Java_<pkg>_<Class>_<method>`.
- **Dynamic registration:** Decompile `JNI_OnLoad` in Ghidra and inspect the `JNINativeMethod[]` struct array passed to `RegisterNatives(env, clazz, methods, count)`—each entry holds `(name, signature, fnPtr)`.
- Hand off complex native ARM64/x86_64 algorithms to `ctf-reverse`.

## Extended Android & iOS Static Packaging Tooling (Atlas)

- **Android App Bundles & Signing:** `bundletool build-apks` extracts `.aab` archives into inspectable `.apk` sets; `apksigner` / `uber-apk-signer` re-sign modified lab packages cleanly.
- **Automated Static Scanning:** `MobSF` (Docker) inventories Android/iOS manifests, exported components, hardcoded URLs/Firebase endpoints, permissions, and binary protections against **OWASP MASTG**.
- **iOS Static & Device Inspection:** `otool -lL`, `jtool2`, `class-dump`, `Hopper`, and `libimobiledevice` / `ideviceinstaller` / `ios-deploy` for inspecting Mach-O slices, entitlements, and Keychain configurations.
