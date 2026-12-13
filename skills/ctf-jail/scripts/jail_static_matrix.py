#!/usr/bin/env python3
"""Static reachability matrix for Python jail sources (stdlib only, offline)."""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

DEFAULT_BLOCKED = (
    "eval",
    "exec",
    "compile",
    "open",
    "__import__",
    "breakpoint",
    "globals",
    "locals",
    "vars",
    "input",
    "getattr",
    "setattr",
    "delattr",
    "memoryview",
    "help",
    "exit",
    "quit",
)
SINK_ATTRS = (
    "__builtins__",
    "__globals__",
    "__subclasses__",
    "__bases__",
    "__mro__",
    "__class__",
    "__dict__",
    "__code__",
    "__getattribute__",
    "__reduce__",
    "__init_subclass__",
    "f_globals",
    "f_builtins",
    "func_globals",
    "gi_frame",
)
RISKY_MODULES = frozenset(
    {
        "os",
        "sys",
        "subprocess",
        "socket",
        "ctypes",
        "pty",
        "importlib",
        "builtins",
        "shutil",
        "pickle",
        "marshal",
        "code",
        "codeop",
        "platform",
        "signal",
        "resource",
        "threading",
        "multiprocessing",
        "pathlib",
        "gc",
        "inspect",
    }
)


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="jail_static_matrix.py",
        description="Report blocked-name hits, reachable imports, and long "
        "attribute chains in a Python jail snippet.",
        epilog="Example: cat payload.py | python3 jail_static_matrix.py -",
    )
    parser.add_argument("path", nargs="?", default="-", help="jail source file, or - for stdin (default)")
    parser.add_argument("--blocked", default="", help="comma-separated extra names to treat as blocked")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON instead of text")
    parser.add_argument(
        "--max-chains", type=int, default=20, help="cap reported attribute chains (default 20)"
    )
    return parser.parse_args(argv)


def read_source(path):
    if path == "-":
        return sys.stdin.read(), "<stdin>"
    return Path(path).read_text(encoding="utf-8", errors="replace"), path


def chain(node):
    ops: list[tuple[str, str | None]] = []
    base = "?"
    cur = node
    while True:
        if isinstance(cur, ast.Attribute):
            ops.append(("attr", cur.attr))
            cur = cur.value
        elif isinstance(cur, ast.Subscript):
            ops.append(("sub", None))
            cur = cur.value
        elif isinstance(cur, ast.Call):
            ops.append(("call", None))
            cur = cur.func
        elif isinstance(cur, ast.Name):
            base = cur.id
            break
        elif isinstance(cur, ast.Constant):
            base = repr(cur.value)
            break
        else:
            try:
                base = ast.unparse(cur)
            except Exception:
                base = "?"
            break
    ops.reverse()
    text = base
    attrs = 0
    for kind, name in ops:
        if kind == "attr" and name is not None:
            text += "." + name
            attrs += 1
        elif kind == "sub":
            text += "[...]"
        else:
            text += "()"
    return text, attrs


def collect(tree, blocked, max_chains):
    hits = []
    imports = []
    chains = []
    seen_chains = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in blocked:
            hits.append({"line": node.lineno, "kind": "name", "name": node.id})
        elif isinstance(node, ast.Attribute) and node.attr in SINK_ATTRS:
            hits.append({"line": node.lineno, "kind": "attribute", "name": node.attr})
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(
                    {
                        "line": node.lineno,
                        "module": alias.name,
                        "form": "import",
                        "risky": alias.name.split(".")[0] in RISKY_MODULES,
                    }
                )
        elif isinstance(node, ast.ImportFrom):
            module = "." * node.level + (node.module or "")
            imports.append(
                {
                    "line": node.lineno,
                    "module": module,
                    "form": "from",
                    "risky": (node.module or "").split(".")[0] in RISKY_MODULES,
                }
            )
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "__import__"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            name = node.args[0].value
            imports.append(
                {
                    "line": node.lineno,
                    "module": name,
                    "form": "__import__",
                    "risky": name.split(".")[0] in RISKY_MODULES,
                }
            )

    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            _, attrs = chain(node)
            if attrs < 3:
                continue
            top: ast.AST = node
            while isinstance(parents.get(top), (ast.Attribute, ast.Subscript, ast.Call)):
                top = parents[top]
            text, attrs = chain(top)
            line = getattr(top, "lineno", 0)
            if (line, text) not in seen_chains:
                seen_chains.add((line, text))
                chains.append({"line": line, "chain": text, "attributes": attrs})

    chains.sort(key=lambda item: (item["line"], item["chain"]))
    hits.sort(key=lambda item: (item["line"], item["name"]))
    imports.sort(key=lambda item: (item["line"], item["module"]))
    return hits, imports, chains[:max_chains]


def render(name, source, hits, imports, chains):
    out = ["jail_static_matrix: source={} lines={}".format(name, source.count("\n") + 1), ""]
    out.append(f"Blocked-name hits ({len(hits)}):")
    if hits:
        for hit in hits:
            out.append("  line {:<4} {:<9} {}".format(hit["line"], hit["kind"], hit["name"]))
    else:
        out.append("  none")
    out.append("")
    out.append(f"Reachable imports ({len(imports)}):")
    if imports:
        for item in imports:
            tag = "risky" if item["risky"] else "safe"
            out.append(
                "  line {:<4} {:<10} {:<14} {}".format(item["line"], item["form"], item["module"], tag)
            )
    else:
        out.append("  none")
    out.append("")
    out.append(f"Attribute chains, length >= 3 ({len(chains)}):")
    if chains:
        for item in chains:
            out.append("  line {:<4} {}  (len {})".format(item["line"], item["chain"], item["attributes"]))
    else:
        out.append("  none")
    out.append("")
    out.append(f"Summary: {len(hits)} blocked hits, {len(imports)} imports, {len(chains)} long chains")
    return "\n".join(out)


def main(argv=None):
    args = parse_args(argv)
    try:
        source, name = read_source(args.path)
    except OSError as exc:
        print(f"error: cannot read {args.path}: {exc}", file=sys.stderr)
        return 2
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        print(f"error: {name}:{exc.lineno}: {exc.msg}", file=sys.stderr)
        return 2

    blocked = set(DEFAULT_BLOCKED)
    blocked.update(part.strip() for part in args.blocked.split(",") if part.strip())
    hits, imports, chains = collect(tree, blocked, max(0, args.max_chains))

    if args.json:
        print(
            json.dumps(
                {"source": name, "blocked_hits": hits, "imports": imports, "attribute_chains": chains},
                indent=2,
            )
        )
    else:
        print(render(name, source, hits, imports, chains))
    return 0


if __name__ == "__main__":
    sys.exit(main())
