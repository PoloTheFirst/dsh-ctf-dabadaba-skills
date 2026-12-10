# Anti-Analysis, Packing & VM Obfuscation

Use when `strings` is thin, the entry point is a stub, or the disassembly is one dispatch loop. The goal is to reach
the check routine, not to defeat every trick in order.

## Detect before you fight

```bash
file ./bin; readelf -lW ./bin | grep -E 'INTERP|LOAD'; readelf -sW ./bin | head
strings -a -n 6 ./bin | head -50; rabin2 -I ./bin 2>/dev/null || true
```

- `readelf -S` shows unusual sections (`.upx0`, `.packed`, high-entropy `.data`) and a tiny `.text`.
- `checksec` reports `PIE`, `NX`, `RELRO`, `Canary`; a static binary with no `INTERP` means a custom runtime or Go/Rust.
- Entropy: `binwalk -E` (or a 256-bucket histogram) localises compressed or encrypted regions.

## Anti-debug and anti-VM

- `ptrace(PTRACE_TRACEME)` returning non-zero, `ptrace(PTRACE_PEEKTEXT)` self-tests, and `prctl(PR_SET_DUMPABLE)`.
- `/proc/self/status` `TracerPid`, `/proc/self/maps` for `gdb`/`ld.so` artifacts, `getppid()` sanity checks.
- Timing: `rdtsc` deltas, `clock_gettime`, `gettimeofday` around a block; a big delta means a debugger stepped it.
- Signal handlers on `SIGTRAP`, `SIGSEGV`, `SIGILL` used as control flow (a breakpoint becomes a feature).
- VM tells: `cpuid` hypervisor bit, MAC prefix of the NIC, disk serial, `systemd-detect-virt`, low core count.
- Bypass: patch the branch at the check with `r2 -w` (`wx 9090`), set the return value in `gdb` (`return 0`), or run
  under `qiling`/`unicorn` where no real `ptrace` exists.

## Packing

- **UPX:** `upx -d` works when the header is untouched; a patched magic needs manual unpack.
- **Manual unpack:** break on `VirtualProtect`/`mprotect`, watch for a large `PAGE_EXECUTE_READWRITE` region, set a
  hardware breakpoint at the resolved target, dump with `process_vm_readv`/`gdb dump memory`, fix the import table.
- **.NET/Java:** `dnSpy`/`ILSpy`, `jdeps`+`CFR`; a packer is usually a `Assembly.Resolve` hook or a custom classloader.
- **PyInstaller:** `pyinstxtractor`, then decompile the `.pyc` with the matching Python version.

## VM obfuscation

- Recognise the dispatch: a loop with one indirect jump whose table lives in `.rodata`; handlers are a fixed set of
  small blocks mutating a context struct.
- Recover the table: dump `table[op]` addresses, then lift each handler into a semantic (`push`, `xor`, `load`, `cmp`).
- `vm_recover.py table --blob file.bin --spec vm.json --limit 8` dumps an opcode table when the format is regular;
  `run` emulates under a step cap; `search` does BFS to a goal predicate — use it when the bytecode is data, not code.
- Alternatively reimplement the interpreter from the handlers and run the bytecode natively; symbolic execution
  (`angr`) is the fallback when the state space explodes.
- Watch for handler-level junk: dead writes, opaque predicates (`x*x >= 0`), and a second dispatch layer.

## Language runtimes

- **Go:** `gopclntab` (function names), `runtime.morestack`, goroutine scheduling around `runtime.newproc`; `GoReSym`
  recovers symbols from a stripped binary.
- **Rust:** panic strings and `core::fmt` calls in `.rodata`; `rustfilt` demangles; `Option`/`Result` checks appear as
  branches on a discriminant byte.
- **.NET:** metadata tables survive; `dnSpy` decompiles even obfuscated names (`ConfuserEx` needs devirtualisation).
- **WASM:** `wasm2wat`/`wasm-decompile`, look for host imports (`fd_write`, `environ_get`) and a dispatch table.

## Discipline

- Patch in a copy; keep a pristine binary and record every patch as a byte range.
- Note the anti-analysis checks you bypassed — the writeup should say which one mattered.

Sources: topic coverage informed by SeaOf0/dsh-redteam-model `modes/ctf-solver/refs/ctf-reverse` (MIT); distilled,
shortened and rewritten for this repository's 150-line reference budget.
