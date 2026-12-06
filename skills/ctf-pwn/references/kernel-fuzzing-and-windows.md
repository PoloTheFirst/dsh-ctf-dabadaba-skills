# Kernel Labs, Fuzzing Triage & Windows Binary Debugging

## Linux Kernel & QEMU CTF Inspection

```bash
# Unpack initramfs cpio archives safely into a dedicated folder
mkdir rootfs && (cd rootfs && cpio -idmv < ../initramfs.cpio)

# Extract ELF symbols from bzImage for static analysis in Ghidra/GDB
extract-vmlinux bzImage > vmlinux
vmlinux-to-elf bzImage vmlinux.elf

# Inspect kernel module (.ko) symbols, ioctl handlers & protections
modinfo challenge.ko
readelf -Ws challenge.ko | grep -iE 'ioctl|read|write|open|init'
```

- Verify QEMU launch flags (`-cpu`, `-append` for `kaslr`/`nokaslr`, `smep`, `smap`, `pti`/`kpti`, `slab_nomerge`) and attach `gdb` remotely via `-s` (`target remote :1234`) in authorized local QEMU labs.

## Fuzzing Harness & Crash Triage (`AFL++`, `Valgrind`, `ASan`)

- Recompile open-source CTF targets with `-fsanitize=address,undefined -g` (or run uninstrumented binaries under `valgrind --tool=memcheck --track-origins=yes ./target`) to localize out-of-bounds reads, uninitialized memory, and use-after-free faults to exact source lines.
- Use `AFL++` (`afl-fuzz`) or `libFuzzer` with a minimal deterministic corpus to surface edge-case parser crashes cleanly; minimize reproducers with `afl-tmin`.
- Use **`rr record ./target`** + **`rr replay`** on Linux for deterministic reverse-step debugging of race conditions or heap corruption.

## Windows Application Debugging (Linux Lab or Windows VM)

- Check PE mitigations (`ASLR`/`DYNAMICBASE`, `DEP`/`NXCOMPAT`, `SafeSEH`, `CFG`) via `pefile`, `checksec`, or `dumpbin /headers`.
- From Linux, inspect Windows binaries via `WINEDEBUG=+relay wine ./app.exe`, `winedbg --gdb`, `qiling`, or `speakeasy`.
- Inside a Windows lab VM, use **WinDbg** (`!analyze -v`, `lm`, `k`) or **x64dbg** to trace exceptions, structured exception handlers (SEH), and heap metadata.

## Browser JS Engines, macOS Mach-O, Kernel Diagnostics & Multi-Language Fuzzing (Atlas)

- **Kernel crash & sanitizer diagnostics:** `drgn` (programmable Python kernel debugger), `crash` (kernel vmcore inspection), `KASAN` / `KCSAN` / `UBSAN` kernel builds, and `syzkaller` (coverage-guided syscall fuzzing).
- **Browser / JavaScript engine triage:** Build or run standalone `d8` (V8), `jsc` (JavaScriptCore), or SpiderMonkey shells first before testing inside a full browser sandbox; inspect TurboFan/Maglev IR graphs with `--allow-natives-syntax --trace-turbo --print-opt-code` and **Turbolizer**; engine/DOM fuzzers include `Fuzzilli` and `Domato`.
- **macOS Mach-O inspection:** `LLDB`, `otool -lL`, `codesign -dv --entitlements -`, `jtool2`, `dyld` shared-cache notes, and `class-dump` (Objective-C headers & hardened-runtime entitlements).
- **Windows Time Travel Debugging:** `TTD` inside WinDbg records deterministic instruction-level traces so backward stepping isolates memory corruption without nondeterminism.
- **Multi-language & protocol fuzzers / symbolic analysis:** `honggfuzz`, `boofuzz` (network protocol fuzzing), `radamsa` (mutation generation), `atheris` (Python), `cargo-fuzz` (Rust), `go-fuzz` (Go), `Jazzer` (JVM), `KLEE`, and `S2E` (LLVM/full-system symbolic execution).
