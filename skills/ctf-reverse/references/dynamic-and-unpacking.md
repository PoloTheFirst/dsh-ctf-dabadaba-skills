# Dynamic Observation, Unpacking & Constraint Solving

## Safe Dynamic Baseline

Run unknown CTF binaries inside an isolated container or VM when executing dynamically:

```bash
strace -f -s 128 ./target < sample_input
ltrace -s 128 ./target < sample_input
gdb -batch -ex "info functions" -ex "info files" ./target
```

## Unpacking Verification

- Confirm packer signatures first (`upx -t <binary>`, section entropy `>7.2`, abnormal entry point outside `.text`).
- For standard UPX, test `upx -d -o unpacked <binary>` on a copy.
- When dumping runtime-decrypted sections from a debugger, validate reconstructed ELF/PE headers and re-run `scripts/binary_triage.py` on the dump before static analysis.

## Constraint Modeling (`z3`)

- Translate pure byte/bitvector validation equations into `z3.BitVec` variables (`8`-bit or `32`-bit) with explicit ASCII range bounds (`0x20 <= b <= 0x7e`).
- Confirm uniqueness of solutions by adding a negation constraint (`s.add(Or([v != m[v] for v in vars]))`) to verify whether multiple inputs satisfy the check.
- Remember that emulation (`unicorn`/`qiling`) approximates OS syscalls; validate final answers against the target environment.
