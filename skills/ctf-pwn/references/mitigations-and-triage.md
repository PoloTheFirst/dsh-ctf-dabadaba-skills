# Binary Mitigations, Libc Parity & Seccomp Triage

## Mitigation Matrix

| Protection | Purpose | Verification Command |
| :--- | :--- | :--- |
| **Stack Canary** | Detects contiguous stack-frame overwrites before return | `checksec --file=./target` / `__stack_chk_fail` |
| **NX (DEP)** | Marks stack and heap non-executable (`PT_GNU_STACK` without `X`) | `readelf -l ./target \| grep GNU_STACK` |
| **PIE + ASLR** | Randomizes executable base address per run | `readelf -h ./target` (`DYN` vs. `EXEC`) |
| **RELRO** | Marks GOT entries read-only after dynamic linker resolution (Full RELRO) | `readelf -d ./target \| grep BIND_NOW` |
| **Seccomp** | Restricts allowed kernel syscalls via BPF filter | `seccomp-tools dump ./target` |

## Local Environment Parity

- Always test against the challenge's provided `Dockerfile` or pinned `libc.so.6` + loader (`ld-linux`).
- Verify glibc version string directly: `strings libc.so.6 | grep "GNU C Library"`.
- Confirm allocator behavior differences across glibc 2.31, 2.35, 2.39+ (safe-linking pointer mangling, tcache key/count checks, `_IO_FILE` vtable verification) before drawing conclusions about heap invariants.
