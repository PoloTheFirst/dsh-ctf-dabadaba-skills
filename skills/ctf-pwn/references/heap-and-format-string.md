# Heap Exploitation & Format Strings

Use when the bug is a lifetime error (use-after-free, double free), an off-by-one, or a `printf` with a user string.
Everything below assumes a glibc version you have confirmed with `ldd --version` — the mitigations changed at 2.26
(tcache), 2.29 (tcache double-free check), 2.32 (safe-linking) and 2.34 (no hooks).

## Heap map you must hold in your head

- A chunk is `prev_size | size | user data`; `size` is 16-byte aligned, low bits are `PREV_INUSE(1)`, `IS_MMAPPED(2)`,
  `NON_MAIN_ARENA(4)`.
- **tcache** (2.26+): per-size singly linked list, 7 entries by default, `next` stored in the first 8 bytes of the user
  data; 2.32+ stores `next` as `ptr >> 12` (safe-linking).
- **fastbin** (< 0x80): singly linked, LIFO, with a double-free check on the top entry only.
- **unsorted bin**: a freed chunk with no size match lands here and its `fd`/`bk` point into `main_arena` — a leak of
  libc when you can read them.
- `main_arena` offset is libc-version-specific; get it from the same libc you were given, never from memory.

## Primitive ladder

1. **Leak**: unsorted-bin `fd` (libc), a heap pointer from tcache `next` (heap), or a stack address from an
   uninitialised buffer. One leak usually decides the whole exploit.
2. **Overlap**: UAF reallocated as a different type, or an off-by-one null overwriting the next chunk's size low byte
   to shrink it and free a fake chunk inside the neighbour.
3. **Write**: tcache poisoning (overwrite `next` to a target, watch safe-linking: `target >> 12`), fastbin dup,
   unsorted-bin attack (`bk` write), or a `largebin` attack on newer glibc.
4. **Execute**: overwrite `__free_hook`/`__malloc_hook` on <= 2.33, `exit_funcs`/`_IO_list_all` (FSOP) or a GOT entry
   on partial RELRO, then trigger.

## Named techniques worth recognising

- **House of Force** (top chunk size `-1`), **House of Spirit** (free a fake chunk on the stack), **House of Orange**
  (unsorted bin -> `_IO_FILE` overwrite), **House of Einherjar** (consolidate backwards with a forged `prev_size`).
- **tcache stashing unlink**, **largebin attack**, **FSOP** (`_IO_str_overflow`, `_IO_wfile_jumps`), and **exit
  handler** overwrite on 2.34+ where hooks are gone.

## Format strings

- Positional arguments: `%7$p` reads the 7th argument slot; on x86-64 the first six are registers, so stack values
  start at `%6$p`.
- Leak: `%p` (stack/canary), `%s` with a pointer you control on the stack, `%n$s` for a specific slot.
- Write: `%n` (4 bytes), `%hn` (2), `%hhn` (1). Split a 64-bit target into two `%hn` writes to stay under the width
  limit; `pwntools` `fmtstr_payload(offset, {addr: value})` does the maths.
- `printf` with no arguments in the prototype (`printf(buf)`) is the bug; a `printf("%s", buf)` call is not.
- Put the target address at the *end* of the payload when the offset allows, so `%n` writes land after the read.

## Control flow

- **ret2csu** for `__libc_csu_init` gadgets when `pop rdi` is absent; **ret2dlresolve** when there is no libc leak.
- **SROP** when `rax` can be set to 15 and a `syscall` exists — see [srop-x86_64.md](srop-x86_64.md).
- **one_gadget** constraints are real: check the registers and stack alignment before trusting it.

## seccomp and sandboxes

- `seccomp-tools dump ./bin` shows the filter; typical CTF filter is `open/read/write` only (ORW).
- ORW shellcode: `open("/flag")`, `read(fd, buf, n)`, `write(1, buf, n)` — 60-70 bytes, no libc.
- If `open` is blocked but `openat` is not (or `sendfile` is allowed), rewrite the chain; if only `read/write` on an
  existing fd is allowed, find the flag already open.

## Debugging discipline

- Anchor the heap with `pwndbg` `vis_heap_chunks`, `bins`, `tcachebins`; note the exact libc build and every offset
  in `out/offsets.md`.
- Reproduce locally with the provided libc (`patchelf --set-interpreter`) before touching the remote service.

Sources: topic coverage informed by SeaOf0/dsh-redteam-model `modes/ctf-solver/refs/ctf-pwn` (MIT); distilled,
shortened and rewritten for this repository's 150-line reference budget.
