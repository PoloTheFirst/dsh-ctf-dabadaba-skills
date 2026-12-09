# SROP on x86-64 (`rt_sigframe` Layout)

## Frame Convention

- `sigreturn` reads the whole register set from a `rt_sigframe` the kernel expects at `rsp - 8`: the frame must start 8 bytes below the value of `rsp` at the `syscall` instruction.
- Layout is `struct rt_sigframe { void *pretcode; struct ucontext uc; }`, so `uc` (and therefore the `sigcontext`) begins exactly at `rsp`: `uc_mcontext` sits at `rsp + 40`.

## `sigcontext` Offsets (from `rsp`)

| Field | Offset | Field | Offset |
| :--- | :--- | :--- | :--- |
| `rdi` | +64 | `rax` (syscall number) | +104 |
| `rsi` | +72 | `rsp` | +120 |
| `rdx` | +96 | `rip` | +128 |
| `eflags` | +136 | `cs` | +144 |
| `fpstate` | +184 | | |

## Building the Frame

- Byte-verify the gadget before trusting a disassembly: `0x13370c4` decoded as `add eax, imm32` while the real `0f 05 c3` sequence began one byte earlier at `0x13370c3`.
- Get the syscall number for free: `read` leaves the byte count in `rax`, so a `read(0, buf, 15)` that receives 15 bytes leaves `rax = 15` (`rt_sigreturn`) with no `mov` in the chain; the same trick with one byte selects `write`.
- Validate the layout with a single `write(1, &frame, n)` frame before building the real one - a wrong `rsp` or offset pair faults inside the `syscall`, the correct one prints the frame as raw bytes.
- Exec-free payout when the code page is `--xp` and the stack is NX: `open("flag.txt")` then `sendfile(1, 3, NULL, 0x100)` from the same frame, since no writable-executable mapping exists to stage shellcode in.
- One frame per syscall: `sigreturn` restores `rsp` from the frame, so a multi-syscall chain re-points the frame and returns through `syscall` again rather than nesting calls.