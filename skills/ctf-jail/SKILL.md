---
name: ctf-jail
description: Escapes and audits restricted execution environments in CTF, covering Python and Bash jails, sandboxed interpreters, seccomp and capability boundaries, source normalization checks, GTFOBins/LOLBAS gadget lookups, format-string and attribute-chain tricks, and policy audits of eval/exec/import restrictions with ast, seccomp-tools, and static jail matrices.
license: MIT
compatibility: python3 >= 3.10, bash, node, seccomp-tools (optional), gdb (optional)
metadata:
  category: jail
  version: "1.4.0"
  upstream: "ljagiello/ctf-skills, Cristallin2006/DSH-CTF-Mode, EvanThomasLuke/Awesome-AI-Hacking-Agents (MIT)"
---

# CTF Jail Escape and Sandbox Boundary Analysis

Use this skill when a challenge restricts what your payload may execute and the goal is a flag, a shell, or a demonstrated policy violation inside that restriction: Pyjail and Bashjail filters, sandboxed interpreters (JavaScript, Lua, Ruby, PHP disable_functions), seccomp and capability boundaries, read-only or chrooted filesystems, and audits of eval/exec/import policy. Hand off binary exploitation (ROP, heap, kernel, seccomp-only pwn chains) to ctf-pwn, browser sandboxes, SSTI and web-app filters to ctf-web, LLM prompt-injection and agent-guardrail challenges to ctf-ai-ml, and constraint/SAT/ASP puzzles that merely resemble a jail to ctf-misc.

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
| Encoding, quoting and NFKC tricks | The filter reads text, the interpreter reads tokens | [references/jail-taxonomy-and-primitives.md](references/jail-taxonomy-and-primitives.md) |
| Shell, seccomp and capability gadgets | A shell or syscall boundary is the obstacle | [references/sandbox-audit-checklist.md](references/sandbox-audit-checklist.md) |
| Parser differentials | Filter and runtime disagree on comments, quotes, or AST shape | [references/jail-taxonomy-and-primitives.md](references/jail-taxonomy-and-primitives.md) |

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

## References & Helpers

- [references/jail-taxonomy-and-primitives.md](references/jail-taxonomy-and-primitives.md) - Classifies jail mechanisms and inventories source-level, runtime, and kernel primitives with a reachability matrix.
- [references/python-jail-escape-patterns.md](references/python-jail-escape-patterns.md) - Python payload families: attribute chains, subclass hunting, frame walking, builtins recovery, and filter bypasses.
- [references/sandbox-audit-checklist.md](references/sandbox-audit-checklist.md) - Ordered audit checklist for seccomp, capabilities, namespaces, filesystem and environment leakage, plus report format.
- [scripts/jail_static_matrix.py](scripts/jail_static_matrix.py) - Stdlib-only static matrix: blocked-name hits, reachable imports, and attribute chains of length three or more.
