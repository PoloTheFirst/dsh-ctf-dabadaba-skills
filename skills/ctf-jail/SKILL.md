---
name: ctf-jail
description: MUST load before bash inside a restricted interpreter or sandbox; bundles scripts/payload_shape.py (payload check, powers, padding). Escapes Python and Bash jails, seccomp and capability boundaries, source normalization checks, and format-string or attribute-chain tricks.
license: MIT
compatibility: python3 >= 3.10, bash, node, seccomp-tools (optional), gdb (optional)
metadata:
  category: jail
  version: "1.8.4-dev.1"
  upstream: "ljagiello/ctf-skills, Cristallin2006/DSH-CTF-Mode, EvanThomasLuke/Awesome-AI-Hacking-Agents (MIT)"
---

# CTF Jail Escape and Sandbox Boundary Analysis

Use this skill when a challenge restricts what your payload may execute and the goal is a flag, a shell, or a demonstrated policy violation inside that restriction: Pyjail and Bashjail filters, sandboxed interpreters (JavaScript, Lua, Ruby, PHP disable_functions), seccomp and capability boundaries, read-only or chrooted filesystems, and audits of eval/exec/import policy. Hand off binary exploitation (ROP, heap, kernel, seccomp-only pwn chains) to ctf-pwn, browser sandboxes, SSTI and web-app filters to ctf-web, LLM prompt-injection and agent-guardrail challenges to ctf-ai-ml, and constraint/SAT/ASP puzzles that merely resemble a jail to ctf-misc.

**Start here.** The `skill` result prints `Base directory for this skill: <path>`; invoke the helper there in ONE bash call: `python3 "<base>/scripts/payload_shape.py" {check,powers,pad}` - e.g. `check @payload.txt --max-len 64 --freq-pow2`, `pad @payload.txt`. Write custom shaping only when no subcommand matches.

## Step 1 - Classify the jail

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

Establish four facts before writing a payload: the interpreter and its version, the filter (regex denylist, token scan, AST walk, length cap, output normalization), the surviving builtins and imports, and the kernel-level boundary (seccomp, capabilities, namespaces, uid/gid).

`bash
python3 --version; bash --version | head -n 1; node --version
strings -n 6 ./jail 2>/dev/null | grep -Ei 'seccomp|prctl|chroot|cap_|filter' | head
seccomp-tools dump ./jail 2>/dev/null || true
printf 'probe\n' | ./jail 2>&1 | head -n 5
`

| Signal | Likely class | First family to try |
| :--- | :--- | :--- |
| Source is pasted and scanned for words | Text/regex filter | Encoding and tokenizer tricks |
| Code is parsed, then executed | AST policy | Parser differentials, object-graph traversal |
| eval/exec present, builtins trimmed | Builtins jail | Builtins recovery, frame walking |
| seccomp or capability drop visible | Kernel sandbox | Gadget escalation, fd and /proc routes |
| Restricted shell or fixed argv | Shell jail | GTFOBins/LOLBAS, expansion tricks |

## Step 2 - Enumerate what is actually reachable

Run the static matrix on the challenge's filter source, or on the payload you intend to send. It reports blocked-name hits, imports the snippet can reach, and attribute chains of length three or more that lead to the object graph.

`bash
python3 skills/ctf-jail/scripts/jail_static_matrix.py challenge.py
cat payload.py | python3 skills/ctf-jail/scripts/jail_static_matrix.py -
python3 skills/ctf-jail/scripts/jail_static_matrix.py --json challenge.py
`

Read the three sections in order. Blocked-name hits show what the filter intends to remove, imports show what the process can still reach, and long attribute chains show whether dunder traversal survives the filter.

## Step 3 - Pick an escape family

| Family | When it applies | Details |
| :--- | :--- | :--- |
| Attribute and subclass traversal | Names are filtered but attribute syntax is not | [references/python-jail-escape-patterns.md](references/python-jail-escape-patterns.md) |
| Builtins and frame recovery | eval/exec survives, builtins are trimmed | [references/python-jail-escape-patterns.md](references/python-jail-escape-patterns.md) |
| Encoding, quoting and NFKC tricks | The filter reads text, the interpreter reads tokens; NFKC also pays a character cap | [references/jail-taxonomy-and-primitives.md](references/jail-taxonomy-and-primitives.md) |
| Shell, seccomp and capability gadgets | A shell or syscall boundary is the obstacle | [references/sandbox-audit-checklist.md](references/sandbox-audit-checklist.md) |
| Parser differentials | Filter and runtime disagree on comments, quotes, or AST shape | [references/jail-taxonomy-and-primitives.md](references/jail-taxonomy-and-primitives.md) |
| Compiler as the jail (Zig comptime) | The service compiles your source and grades the compiler's own output | [references/jail-taxonomy-and-primitives.md](references/jail-taxonomy-and-primitives.md) |

- NFKC as a length cheat: write the payload in fullwidth compatibility forms (`ｐｒｉｎｔ` for `print`) so the cap counts one glyph per character, then let the normalisation the jail applies fold them back to ASCII. Count `len(unicodedata.normalize('NFKC', payload))` - the cap binds the normalised program, so measure after normalisation, not before.
- Letter bans do not survive a shell: `sh -c` filters ban words (`cat`, `flag`), never the character-level routes - `$0`/`${0}` re-executes `/bin/sh` with no letters in the payload, and `${IFS}`/globs spell arguments the filter never sees. When whitespace is not in the allowlist either, forgo argv: `$(<glob)` reads a file inside a substitution and bash prints the content as its `command not found` diagnostic.
- Flush ordering: a buffered child flushes only when it exits, so a jail that looks hung is usually waiting on EOF - send the payload, close stdin, then read; a silent prompt is not a dead end.
- Compiler-as-jail recognition: the service splices your input as a literal (`var input = [_]u8{...}`), builds it with a fixed toolchain (`-fno-emit-bin`), and pays only when a derived string appears in the compiler's own output - the compiler, not the program, is what you escape.
- Zig comptime route: a top-level `comptime { ... }` block runs the work at compile time; the 1000-backwards-branch budget is shared inside one block but resets per top-level declaration, so chunk the work into several `const`s joined with `++` and surface a result with `@compileError`, the only output channel a `-fno-emit-bin` build gives you.
- Trap: buffered stdout plus a hard wall-clock cap means a correct payload can look like silence - a killed process never flushes, so read "no output" as unknown, not as a wrong answer, and re-run with a smaller chunk.

Keep the payload minimal and remove one element at a time until it breaks; the element that breaks it identifies the real control.

## Step 4 - Verify and write up

- Reproduce the escape locally in the same interpreter version and with the same filter, not an approximation.
- Quote the exact filter rule or seccomp branch you bypassed, plus the command output that proves it.
- Record whether the harness normalizes output, and whether the flag path relied on that normalization.
- Hand the final write-up to ctf-writeup: challenge class, filter, primitive, payload, root cause, and the fix a defender would apply.

`bash
python3 solve.py                       # confirm the payload end to end
python3 -c 'import ast; ast.parse(open("solve.py").read())'
diff <(./jail < payload.txt) <(./oracle < payload.txt) || true
`

## Checkpoint discipline
- Use `scripts/payload_shape.py` to test length, alphabet and power-of-two padding constraints before iterating payloads: `check`, `powers` and `pad`.
- Persist the reachable gadget list and the shortest working payload to `out/` once found, then extend from it.

## References & Helpers

- [references/jail-taxonomy-and-primitives.md](references/jail-taxonomy-and-primitives.md) - Classifies jail mechanisms and inventories source-level, runtime, and kernel primitives with a reachability matrix.
- [references/python-jail-escape-patterns.md](references/python-jail-escape-patterns.md) - Python payload families: attribute chains, subclass hunting, frame walking, builtins recovery, and filter bypasses.
- [references/sandbox-audit-checklist.md](references/sandbox-audit-checklist.md) - Ordered audit checklist for seccomp, capabilities, namespaces, filesystem and environment leakage, plus report format.
- [scripts/jail_static_matrix.py](scripts/jail_static_matrix.py) - Stdlib-only static matrix: blocked-name hits, reachable imports, and attribute chains of length three or more.
- [scripts/payload_shape.py](scripts/payload_shape.py) - Stdlib-only constrained-payload validator and padding planner for length, alphabet, dot/whitespace bans and power-of-two character frequencies; e.g. `python3 skills/ctf-jail/scripts/payload_shape.py check 'aabb' --freq-pow2`.
