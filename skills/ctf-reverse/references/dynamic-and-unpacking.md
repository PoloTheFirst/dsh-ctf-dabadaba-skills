# Dynamic Observation, Unpacking & Constraint Solving

## Safe Dynamic Baseline

Run unknown CTF binaries inside an isolated container or VM when executing dynamically:

```bash
strace -f -s 128 ./target < sample_input
ltrace -s 128 ./target < sample_input
gdb -batch -ex "info functions" -ex "info files" ./target
```

## Mount-less Runner

- The sandbox runner takes the handout directory (mounted read-only at `/challenge`, `/work` a tmpfs) and reports only `returncode`, the digest of the captured stdout, and a trace path - never the stdout body.
- When the target is not visible (`find /` misses it, `./target` exits 127) and the image has no shell tooling, inline the binary: `echo '<b64>' | base64 -d > /tmp/u && chmod +x /tmp/u && cd /tmp && ./u`.
- Prove behaviour by predicting the exact stdout bytes and comparing the digest of the predicted output with the reported digest; that turns a hash-only runner into an oracle.

## Unpacking Verification

- Confirm packer signatures first (`upx -t <binary>`, section entropy `>7.2`, abnormal entry point outside `.text`).
- For standard UPX, test `upx -d -o unpacked <binary>` on a copy.
- **UPX with the tables destroyed** (`file` reports no packer, `readelf`/`objdump` refuse with `no section headers` or both `PT_LOAD`s claiming file offset 0): detect from the stub instead of the headers - `strings -a <binary> | grep -m1 -i upx`, the `UPX!` magic at the stub's own offset, a ~9-10 KB entry stub whose `readelf -h` entry point lies in the last segment, and `p_offset == 0` on every `PT_LOAD`. Parse the segments with `pyelftools` (`ELFFile(...).iter_segments()`) rather than `readelf`, which needs the section table.
- Unpack when `command -v upx` is empty (offline handouts usually ship without it): (a) run the stub under gdb, break on the first jump out of the stub (`popad`-style register restore followed by `jmp`/`push+ret`), then `dump memory` the two mapped ranges and rewrite the ELF headers by hand; (b) emulate the stub in unicorn with the `PT_LOAD`s mapped at their `p_vaddr`, single-step to the same out-of-stub transfer, then dump the now-decompressed pages; (c) when the stub is a plain decompressor, patch a `mov $1,%eax; int3`-style exit at the transfer point and read the written pages from `/proc/<pid>/maps`. Verify by checking that the dumped image has a real entry point, a decodable `.text`, and that `scripts/binary_triage.py` now identifies a C runtime.
- When dumping runtime-decrypted sections from a debugger, validate reconstructed ELF/PE headers and re-run `scripts/binary_triage.py` on the dump before static analysis.

## Seccomp / cBPF Filter Reconstruction

- **Recognise installation:** `syscall(317, ...)` on x86-64 is `seccomp()`, often loop-installed once per filter; the preamble is `prctl(38, 1, 0, 0, 0)` (`PR_SET_NO_NEW_PRIVS`) then `prctl(22, 2, &prog)` / `PTRACE_TRACEME` - eight installs means eight programs to decode, not one.
- **Decode the structs:** `struct sock_fprog { unsigned short len; struct sock_filter *filter; }`, each entry an 8-byte `struct sock_filter { u16 code; u8 jt; u8 jf; u32 k; }`. In a `.data` scan, a run of `0x202020` lens beside `0x23d560`-style pointers is the filter array.
- **Interpret cBPF:** `0x20` loads `k` from packet offset `k` (the syscall number), `0x15` is `if (A == k) goto jt`, `0x08` loads `k` into A, and `0x0c`/`0x1c`/`0xac` are ALU-X (`A += X`, `A -= X`, `A ^= X`) - that set evaluates every real filter.
- **Validate against the kernel:** install a guard filter that loads and returns the syscall number at each program position, and compare your interpreter's verdict with the kernel's; a mismatch is usually `jt`/`jf` read as absolute instead of offsets from the next instruction.
- **The trap:** a filter installed but never consulted is still an oracle when the flag is the input it would accept - invert the accepted syscall/argument shape instead of hunting the syscall the binary "checks".

## Constraint Modeling (`z3`)

- Translate pure byte/bitvector validation equations into `z3.BitVec` variables (`8`-bit or `32`-bit) with explicit ASCII range bounds (`0x20 <= b <= 0x7e`).
- Confirm uniqueness of solutions by adding a negation constraint (`s.add(Or([v != m[v] for v in vars]))`) to verify whether multiple inputs satisfy the check.
- Remember that emulation (`unicorn`/`qiling`) approximates OS syscalls; validate final answers against the target environment.
