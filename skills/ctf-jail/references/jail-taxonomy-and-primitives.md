# Jail Taxonomy and Reachability Primitives

## 1. Mechanism classes

| Class | What restricts you | Typical giveaway |
| :--- | :--- | :--- |
| Text filter | Source string is regex-matched before execution | Challenge shows a denylist, or rejects a word you never ran |
| Token filter | Source is tokenized, then reassembled | Comments, spacing, or quote style change the verdict |
| AST policy | Parsed with ast, then rejected or rewritten | Error messages name node types, or only some syntax fails |
| Builtins jail | Interpreter runs, builtins are removed or replaced | NameError on ordinary calls, but literals still work |
| Import jail | Import hook or sys.modules preload | Specific modules resolve to stubs or raise ImportError |
| Shell jail | Fixed argv, restricted shell, no exec | Command substitution or redirection fails selectively |
| Kernel sandbox | seccomp, capabilities, namespaces, uid drop | Crash on a syscall, EPERM on open, empty /proc |
| Container | Read-only root, no devices, cgroup limits | Filesystem is frozen but the interpreter is normal |

## 2. Source-level filter behaviors

- A regex denylist looks for substrings, so the bypass space is spelling: case, escapes, char codes, concatenation, comments, and Unicode normalization.
- A token scan sees names as tokens, so spelling tricks fail and structure tricks (nesting, decorators, comprehensions) matter instead.
- An AST policy sees structure, so the bypass space is grammar: what the checker fails to visit (nested scopes, decorators, comprehension targets, match statements, defaults, annotations, f-string internals).
- A length cap forces compaction: short names, walrus reuse, and single-expression payloads.
- Output normalization may rewrite your result before comparison; confirm whether it strips whitespace, case, or non-printables.

## 3. Runtime primitives

| Primitive | Requires | Shape |
| :--- | :--- | :--- |
| Attribute walk | Attribute syntax and any object | ().__class__.__base__.__subclasses__() |
| Subclass hunting | A reachable list of classes | Index search for a class with a useful method |
| Function globals | Any Python function object | f.__globals__['__builtins__'] |
| Code object | A function or comprehension | f.__code__.co_consts |
| Frame walk | A generator or traceback | g.gi_frame.f_back.f_globals |
| Exception route | try/except allowed | except Exception as e: e.__traceback__.tb_frame |
| Class creation | type or a metaclass reachable | type('X', (object,), {...}) |
| Reduce gadget | Any object with __reduce__ | (os.system, ('id',)) |
| Format string | str.format reachable | '{0.__class__}'.format(()) |
| Import machinery | importlib or __import__ reachable | importlib.import_module('os') |
| ctypes | ctypes importable | ctypes.CDLL(None).system(b'id') |

## 4. Kernel and OS boundary primitives

- seccomp: dump the filter with seccomp-tools, list allowed syscalls, and look for open/openat, execve, socket, and ptrace gaps.
- Capabilities: read CapEff from /proc/self/status, then check capsh --decode for CAP_SYS_ADMIN, CAP_DAC_READ_SEARCH, or CAP_SETUID.
- NoNewPrivs and seccomp mode: both are visible in /proc/self/status and tell you whether setuid helpers can work.
- Namespaces and mounts: compare /proc/self/mountinfo with the host view; a writable bind mount is usually the shortest route.
- File descriptors: inherited descriptors can bypass path checks entirely; enumerate /proc/self/fd before opening files.
- Signals and ptrace: a permitted ptrace or process_vm_readv is a memory read primitive even when files are denied.

## 5. Shell jail primitives

- Restricted bash still expands variables, globs, and command substitution unless explicitly disabled; test each separately.
- Builtin allowlists decide the game: printf, read, mapfile, and source often survive when cat and ls do not.
- GTFOBins and LOLBAS are lookup tables for a permitted binary that can read, write, or spawn; match the exact version and flags.
- Wildcards can encode paths without naming them: /???/???, /bin/c?t, and glob order arguments to a permitted tool.
- IFS, $0, brace slicing, and ANSI-C quoting build strings that a naive filter never sees.
- Whitespace-free allowlists (`set("cpctf" + string.punctuation)`: no space, tab, or newline) forbid argv outright - with no separator no command name can form, so build none: the 9-character `$(</f*/*)` lets the glob `/f*/*` resolve to `/flag/flag.txt` without ever typing `l`, `a`, or `g`, and bash's `$(<file)` shortcut reads it inside the substitution.
- The diagnostic is the dump channel: a payload that is not a valid command makes bash print `<file content>: command not found` on stderr.
- Proof of a glob read is two independent globs returning identical bytes; a single match is a coincidence.

## 6. Reachability matrix

Ask in this order, stop at the first yes: can I call an arbitrary function, can I read an arbitrary attribute, can I reach a module object, can I reach a file descriptor, can I reach a syscall. Each yes collapses the remaining work into payload spelling.

## 7. Verification notes

- Reproduce with the same interpreter build; minor versions differ in what __subclasses__ exposes.
- Prefer deterministic primitives (fixed subclass index search) over index guessing that shifts with imports.
- Keep a stripped-down minimal payload next to the working one; it is the evidence that the primitive, not luck, produced the flag.

## 8. Compiler-generated C (translate-c)

- Family: any language whose compiler emits generated C from attacker-supplied strings - Zig `@cDefine`/`@cInclude` values, Nim `{.emit.}`, Rust build scripts that write a `.c`.
- Zig writes an `@cDefine` value verbatim into the replacement list of the generated `cimport.h` `#define` and honours newlines, so the value `1\nenum\n#include "/app/flag.txt"\n;` becomes a real `#include` and the flag's bytes enter the translation unit as C tokens.
- Readback: in `enum <tokens>` the tag is the flag prefix and the first enumerator is the body; translate-c exposes both as C declaration names, so loop `@typeInfo(c).Struct.decls`, join the names into a string, and surface it with `@compileError`.
- Recognition: a blacklist that rejects only `@` immediately followed by `cInclude`/`embedFile` watches the wrong string - the value of `@cDefine` is the injection point.
- Residual limitation: the decl-name channel needs an identifier-shaped body; a body starting with a digit yields only octal/suffix diagnostics and needs a second primitive.
