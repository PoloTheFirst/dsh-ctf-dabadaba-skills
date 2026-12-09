# Sandbox Audit Checklist

## A. Intake

- Record the interpreter and version, the container image, the uid/gid, and the exact command line.
- When the handout is a thin wrapper that installs the interpreter from a package index, the deployed package is the audit target: `podman cp <ctr>:/usr/lib/python3/site-packages/<pkg> .` and read the codegen - a value interpolated into a template with no escaping (`return f'"{literal_value}"'` over any `chr(0-255)`) is the injection point, not the wrapper.
- Hash the challenge artifacts before running anything; keep the original next to your modified copy.
- Note what the challenge claims to restrict, then verify each claim independently.

## B. Interpreter policy

- Enumerate surviving builtins: sorted(dir(builtins)) compared against a stock interpreter.
- Check import hooks: sys.meta_path, sys.path_hooks, and any preloaded sys.modules entries.
- Check audit hooks: sys.addaudithook registrations and whether they raise or only log.
- Check eval/exec/compile availability, and whether they were replaced by wrappers with narrower globals.
- Confirm whether subprocess, os, ctypes, and importlib resolve to real modules or stubs.

## Measured CPython 3.12.1 audit events

| audited (fatal under a hook that exits) | unaudited |
| :--- | :--- |
| `open`, `exec`, `compile`, `builtins.input`, `sys._getframe`, `import`, `os.system` | module, class, and function attribute access; `__globals__`; `__func__`; `vars()`; dict getitem; `os.environ`; `os.stat`; `print` to stderr |
| `object.__getattr__` on frame, code, generator, or traceback attributes | |

Build the table for a new interpreter by running one tiny probe per operation inside the same hook and recording which ones die.

## C. Source filter review

- Determine the filter stage: raw string, token stream, AST, or post-parse bytecode.
- Test what the filter ignores: comments, string contents, nested functions, decorators, comprehensions, match statements, annotations, f-string internals.
- Test normalization: Unicode NFKC, case folding, whitespace collapse, and line-ending handling.
- Look for a length cap and for output rewriting before comparison.

## D. OS boundary

`bash
cat /proc/self/status | grep -E 'Uid|Gid|Cap|NoNewPrivs|Seccomp'
capsh --decode=$(grep CapEff /proc/self/status | awk '{print $2}') 2>/dev/null
seccomp-tools dump ./jail 2>/dev/null | head -n 60
cat /proc/self/mountinfo | head -n 20
ls -l /proc/self/fd
`

- Map every allowed syscall to a primitive: open/openat gives files, execve gives a shell, socket gives egress, ptrace gives memory.
- Treat a writable mount or an inherited descriptor as a full bypass until proven otherwise.
- Check setuid binaries and file capabilities only if NoNewPrivs is 0.

## E. Filesystem and environment leakage

- Read the environment for flags, tokens, and paths; env is often less protected than the filesystem.
- Check /proc/self/environ, /proc/1/cmdline, and world-readable config files.
- Look for a writable temp directory and for cron, systemd, or shell rc files that execute later.

## F. Timing, TOCTOU and side channels

- Test whether the filter and the executor read the same bytes; a file that changes between check and use is a classic gap.
- Measure response time only when a boolean oracle exists; keep the number of probes bounded.
- Prefer a deterministic primitive over a timing guess in the final write-up.

## G. Evidence format

| Field | Content |
| :--- | :--- |
| Boundary | Interpreter, filter, seccomp, capabilities, uid |
| Primitive | The single weakest control you used |
| Payload | Minimal reproduction, with the stripped variant |
| Proof | Command output, exit code, flag path |
| Root cause | Why the control failed, in one sentence |
| Fix | The specific allowlist, syscall filter, or policy change |

## H. Remediation quick reference

- Replace denylists with allowlists over AST nodes, not over words.
- Run untrusted interpreters with a seccomp allowlist, no capabilities, NoNewPrivs=1, and a read-only root.
- Never pass secrets through the environment of a sandboxed process.
- Drop inherited descriptors and mount only what the challenge needs.
- Log policy violations with the offending source, then fail closed.
