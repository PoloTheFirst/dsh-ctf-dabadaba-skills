# Memory Safety Classes & GDB Triage

## Deterministic GDB Inspection

```bash
gdb -q ./target
(gdb) checksec
(gdb) break main
(gdb) run < test_input.txt
(gdb) info registers
(gdb) backtrace 10
(gdb) x/16gx $rsp
```

## Crash Attribution Checklist

1. **Signal & fault address:** Distinguish null-pointer dereference (`SIGSEGV` near `0x0`), out-of-bounds read/write, stack-canary abort (`SIGABRT` in `__stack_chk_fail`), and heap metadata assertion (`malloc(): corrupted...`).
2. **State isolation:** Confirm whether the issue reproduces deterministically with ASLR disabled (`set disable-randomization on`) vs. enabled.
3. **Defensive verification:** Verify the corresponding fix class:
   - Replace unbounded reads (`gets`, unbounded `scanf("%s")`, unchecked `strcpy`) with length-bounded APIs.
   - Enforce constant format strings (`printf("%s", user_buf)`).
   - Null pointers immediately after `free()` and validate arithmetic before allocation sizes (`calloc` / overflow checks).
   - Compile with `-fstack-protector-strong -D_FORTIFY_SOURCE=2 -fPIE -pie -Wl,-z,relro,-z,now`.

## Extended Heap, Allocator & Sanitizer Diagnostics (Atlas)

- **Allocator inspection & study:** `how2heap` (canonical reference for glibc bin/tcache/safe-linking invariants across versions), `heap-viewer`, `villoc`, and `heapinspect` for visualizing chunk layout and allocation lifecycles.
- **Gadget & ROP inventory:** `rp++` complements `ROPgadget` and `ropper` on large binaries and Windows PEs.
- **Full sanitizer suite:** Build local source reproductions with `-fsanitize=address,undefined` (`ASan`/`UBSan`), `-fsanitize=memory` (`MSan`), or `-fsanitize=thread` (`TSan`) to pinpoint exact root causes rapidly.
