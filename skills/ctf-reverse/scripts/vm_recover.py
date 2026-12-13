#!/usr/bin/env python3
"""Opcode-table and bounded-emulation skeleton for custom bytecode VMs.

Python 3 stdlib only. Three subcommands share one JSON spec:

  opcodes  [{"code": 1, "name": "PUSH", "args": [1]}, ...]   (or "arg_bytes": N)
  handlers {"PUSH": [{"op": "push", "val": {"arg": 0}}], ...}

Expressions: integer literal, {"arg": i}, {"reg": name}, {"pop": true},
{"mem": expr}, or {op: [left, right]} for add sub mul xor and or shl shr mod.
Effects: set reg/val, store addr/val, push val, pop reg, out val, read reg,
jmp addr, jnz val/addr, halt. `read` consumes one byte of --input and is the
branch point for `search`.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys

_BINOPS = {
    "add": lambda x, y: x + y,
    "sub": lambda x, y: x - y,
    "mul": lambda x, y: x * y,
    "xor": lambda x, y: x ^ y,
    "and": lambda x, y: x & y,
    "or": lambda x, y: x | y,
    "shl": lambda x, y: x << y,
    "shr": lambda x, y: x >> y,
    "mod": lambda x, y: x % y,
}


class VmError(ValueError):
    """Bad spec, undecodable bytecode, or an illegal runtime operation."""


class Halt(Exception):
    """The program executed a halt effect."""


class Blocked(Exception):
    """A read effect ran out of input; the state is left at the read."""


class _Jump(Exception):
    def __init__(self, target: int) -> None:
        super().__init__(target)
        self.target = target


class Spec:
    def __init__(self, raw: object) -> None:
        if not isinstance(raw, dict):
            raise VmError("spec must be a JSON object")
        self.word_bits = int(raw.get("word_bits", 64))
        if not 1 <= self.word_bits <= 256:
            raise VmError("word_bits must be between 1 and 256")
        self.mask = (1 << self.word_bits) - 1
        self.by_code: dict[int, tuple[str, list[int]]] = {}
        for entry in raw.get("opcodes") or []:
            if not isinstance(entry, dict):
                raise VmError(f"opcode entry must be an object: {entry!r}")
            try:
                code = int(entry["code"])
                name = str(entry["name"])
            except (KeyError, TypeError, ValueError) as exc:
                raise VmError(f"opcode entry needs code and name: {entry!r}") from exc
            if "args" in entry:
                widths = [int(width) for width in entry["args"]]
            else:
                arg_bytes = int(entry.get("arg_bytes", 0))
                widths = [arg_bytes] if arg_bytes else []
            if code in self.by_code:
                raise VmError(f"duplicate opcode {code}")
            if any(width < 0 for width in widths):
                raise VmError(f"negative operand width in opcode {code}")
            self.by_code[code] = (name, widths)
        self.handlers: dict[str, list[dict]] = {}
        for name, effects in (raw.get("handlers") or {}).items():
            if not isinstance(effects, list) or any(not isinstance(e, dict) for e in effects):
                raise VmError(f"handler {name!r} must be a list of effect objects")
            self.handlers[str(name)] = effects


class State:
    __slots__ = ("data", "mem", "out", "pc", "pos", "regs", "stack")

    def __init__(self, pc: int = 0) -> None:
        self.pc = pc
        self.regs: dict[str, int] = {}
        self.stack: list[int] = []
        self.mem: dict[int, int] = {}
        self.data = b""
        self.pos = 0
        self.out: list[int] = []

    def clone(self) -> State:
        copy = State(self.pc)
        copy.regs = dict(self.regs)
        copy.stack = list(self.stack)
        copy.mem = dict(self.mem)
        copy.data = self.data
        copy.pos = self.pos
        copy.out = list(self.out)
        return copy

    def key(self) -> tuple:
        return (
            self.pc,
            tuple(sorted(self.regs.items())),
            tuple(self.stack),
            tuple(sorted(self.mem.items())),
            self.pos,
        )


def decode(blob: bytes, spec: Spec, pc: int) -> tuple[str, list[int], int]:
    if pc < 0 or pc >= len(blob):
        raise VmError(f"pc {pc} is outside the {len(blob)}-byte blob")
    code = blob[pc]
    if code not in spec.by_code:
        raise VmError(f"unknown opcode 0x{code:02x} at pc {pc}")
    name, widths = spec.by_code[code]
    width = 1 + sum(widths)
    if pc + width > len(blob):
        raise VmError(f"truncated instruction at pc {pc}")
    operands = []
    cursor = pc + 1
    for operand_width in widths:
        operands.append(int.from_bytes(blob[cursor : cursor + operand_width], "big"))
        cursor += operand_width
    return name, operands, width


def _pop(state: State) -> int:
    if not state.stack:
        raise VmError("stack underflow")
    return state.stack.pop()


def _eval(expr: object, state: State, operands: list[int], spec: Spec) -> int:
    if isinstance(expr, bool):
        raise VmError(f"bad expression {expr!r}")
    if isinstance(expr, int):
        return expr
    if not isinstance(expr, dict):
        raise VmError(f"bad expression {expr!r}")
    if "arg" in expr:
        index = int(expr["arg"])
        if not 0 <= index < len(operands):
            raise VmError(f"operand {index} does not exist on this instruction")
        return operands[index]
    if "reg" in expr:
        return state.regs.get(str(expr["reg"]), 0)
    if "pop" in expr:
        return _pop(state)
    if "mem" in expr:
        return state.mem.get(_eval(expr["mem"], state, operands, spec), 0)
    for op, func in _BINOPS.items():
        if op in expr:
            pair = expr[op]
            if not isinstance(pair, list) or len(pair) != 2:
                raise VmError(f"{op} needs a [left, right] pair")
            left = _eval(pair[0], state, operands, spec)
            right = _eval(pair[1], state, operands, spec)
            try:
                return func(left, right) & spec.mask
            except ZeroDivisionError as exc:
                raise VmError(f"{op} by zero") from exc
    raise VmError(f"bad expression {expr!r}")


def _apply(effect: dict, state: State, operands: list[int], spec: Spec) -> None:
    op = effect.get("op")
    if op == "set":
        state.regs[str(effect["reg"])] = _eval(effect["val"], state, operands, spec) & spec.mask
    elif op == "store":
        state.mem[_eval(effect["addr"], state, operands, spec) & spec.mask] = (
            _eval(effect["val"], state, operands, spec) & spec.mask
        )
    elif op == "push":
        state.stack.append(_eval(effect["val"], state, operands, spec) & spec.mask)
    elif op == "pop":
        state.regs[str(effect["reg"])] = _pop(state)
    elif op == "out":
        state.out.append(_eval(effect["val"], state, operands, spec) & spec.mask)
    elif op == "read":
        if state.pos >= len(state.data):
            raise Blocked()
        state.regs[str(effect.get("reg", "acc"))] = state.data[state.pos]
        state.pos += 1
    elif op == "jmp":
        raise _Jump(_eval(effect["addr"], state, operands, spec))
    elif op == "jnz":
        if _eval(effect["val"], state, operands, spec) != 0:
            raise _Jump(_eval(effect["addr"], state, operands, spec))
    elif op == "halt":
        raise Halt()
    else:
        raise VmError(f"unknown effect op {op!r}")


def step(state: State, blob: bytes, spec: Spec) -> tuple[int, str]:
    start = state.pc
    name, operands, width = decode(blob, spec, start)
    if name not in spec.handlers:
        raise VmError(f"no handler for opcode {name!r}")
    target = None
    try:
        for effect in spec.handlers[name]:
            _apply(effect, state, operands, spec)
    except _Jump as jump:
        target = jump.target
    state.pc = target if target is not None else start + width
    return start, name


def advance(
    state: State,
    blob: bytes,
    spec: Spec,
    limit: int,
    goal: dict | None = None,
    trace: list | collections.deque | None = None,
) -> tuple[str, int]:
    steps = 0
    while steps < limit:
        if goal is not None and "halt" not in goal and _goal_hit(goal, state):
            return "goal", steps
        try:
            start, name = step(state, blob, spec)
        except Halt:
            if trace is not None:
                halted = state.pc
                trace.append(
                    {
                        "step": steps + 1,
                        "pc": halted,
                        "op": decode(blob, spec, halted)[0],
                        "regs": dict(state.regs),
                    }
                )
            return "halt", steps + 1
        except Blocked:
            return "blocked", steps
        steps += 1
        if trace is not None:
            trace.append({"step": steps, "pc": start, "op": name, "regs": dict(state.regs)})
    return "step_limit", steps


def _goal_hit(goal: dict, state: State) -> bool:
    if "reg" in goal:
        return state.regs.get(str(goal["reg"]), 0) == int(goal["eq"])
    if "mem" in goal:
        return state.mem.get(int(goal["mem"]), 0) == int(goal["eq"])
    return False


def parse_goal(raw: str) -> dict:
    try:
        goal = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise VmError(f"--goal is not valid JSON: {exc}") from exc
    if not isinstance(goal, dict) or not goal:
        raise VmError("--goal must be a JSON object")
    if "halt" in goal:
        return {"halt": True}
    if ("reg" in goal or "mem" in goal) and "eq" in goal:
        return goal
    raise VmError('--goal needs {"reg": name, "eq": value}, {"mem": addr, "eq": value} or {"halt": true}')


def load_blob(path: str) -> bytes:
    return pathlib.Path(path).read_bytes()


def load_spec(path: str) -> Spec:
    try:
        raw = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise VmError(f"spec is not valid JSON: {exc}") from exc
    return Spec(raw)


def cmd_table(args: argparse.Namespace) -> dict:
    blob = load_blob(args.blob)
    spec = load_spec(args.spec)
    decoded: list[dict] = []
    counts: collections.Counter = collections.Counter()
    cursor = 0
    error = None
    while cursor < len(blob) and len(decoded) < args.limit:
        try:
            name, operands, width = decode(blob, spec, cursor)
        except VmError as exc:
            error = str(exc)
            break
        code = blob[cursor]
        decoded.append({"pc": cursor, "code": code, "op": name, "operands": operands, "width": width})
        counts[name] += 1
        cursor += width
    table = [
        {
            "code": code,
            "name": name,
            "operand_widths": widths,
            "width": 1 + sum(widths),
            "count": counts.get(name, 0),
        }
        for code, (name, widths) in sorted(spec.by_code.items())
    ]
    return {
        "size": len(blob),
        "decoded": decoded,
        "decoded_count": len(decoded),
        "opcode_table": table,
        "next_pc": cursor,
        "error": error,
    }


def cmd_run(args: argparse.Namespace) -> dict:
    blob = load_blob(args.blob)
    spec = load_spec(args.spec)
    state = State()
    state.data = bytes.fromhex(args.input)
    trace: collections.deque = collections.deque(maxlen=args.trace_last)
    status, steps = advance(state, blob, spec, args.max_steps, trace=trace)
    return {
        "size": len(blob),
        "status": status,
        "halted": status == "halt",
        "steps": steps,
        "pc": state.pc,
        "regs": dict(sorted(state.regs.items())),
        "stack": state.stack,
        "mem": {str(key): state.mem[key] for key in sorted(state.mem)},
        "out": state.out,
        "trace": list(trace),
    }


def _replay(blob: bytes, spec: Spec, data: bytes, limit: int) -> tuple[str, int, list]:
    state = State()
    state.data = data
    trace: list[dict] = []
    status, steps = advance(state, blob, spec, limit, trace=trace)
    return status, steps, trace


def cmd_search(args: argparse.Namespace) -> dict:
    blob = load_blob(args.blob)
    spec = load_spec(args.spec)
    goal = parse_goal(args.goal)
    alphabet = sorted(set(args.alphabet.encode("utf-8")))
    if not alphabet:
        raise VmError("--alphabet is empty")
    queue: collections.deque = collections.deque([(State(), b"")])
    visited = {State().key()}
    expanded = 0
    while queue and expanded < args.visited_cap:
        state, fed = queue.popleft()
        state.data = fed
        state.pos = len(fed)
        status, _steps = advance(state, blob, spec, args.max_steps, goal)
        expanded += 1
        if status == "goal" or (status == "halt" and "halt" in goal):
            _, replay_steps, path = _replay(blob, spec, fed, args.max_steps)
            return {
                "found": True,
                "input": fed.decode("utf-8", errors="backslashreplace"),
                "input_hex": fed.hex(),
                "visited": len(visited),
                "expanded": expanded,
                "steps": replay_steps,
                "path": path,
            }
        if status != "blocked" or len(fed) >= args.max_input:
            continue
        for symbol in alphabet:
            child = state.clone()
            child.data = fed + bytes([symbol])
            try:
                step(child, blob, spec)
            except (Halt, Blocked):
                pass
            except VmError:
                continue
            key = child.key()
            if key in visited:
                continue
            visited.add(key)
            queue.append((child, child.data))
    return {
        "found": False,
        "visited": len(visited),
        "expanded": expanded,
        "reason": "visited cap reached" if queue else "queue exhausted",
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Decode a custom VM opcode table, emulate it under a step cap, or BFS for a goal.",
        epilog="Example: python3 vm_recover.py table --blob maze.bin --spec vm.json --limit 8",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    table = sub.add_parser("table", help="dump the opcode table and the first N decoded instructions")
    table.add_argument("--blob", required=True, help="bytecode file")
    table.add_argument("--spec", required=True, help="JSON spec with opcodes and handlers")
    table.add_argument("--limit", type=int, default=16, help="instructions to decode (default 16)")
    table.set_defaults(func=cmd_table)

    run = sub.add_parser("run", help="emulate under a hard step cap and print a JSON trace")
    run.add_argument("--blob", required=True, help="bytecode file")
    run.add_argument("--spec", required=True, help="JSON spec with opcodes and handlers")
    run.add_argument("--max-steps", type=int, default=10000, help="hard instruction cap (default 10000)")
    run.add_argument("--trace-last", type=int, default=8, help="trace entries to keep (default 8)")
    run.add_argument("--input", default="", help="hex bytes available to read effects")
    run.set_defaults(func=cmd_run)

    search = sub.add_parser("search", help="BFS over emulator states to a goal predicate")
    search.add_argument("--blob", required=True, help="bytecode file")
    search.add_argument("--spec", required=True, help="JSON spec with opcodes and handlers")
    search.add_argument("--goal", required=True, help='JSON predicate, e.g. {"reg": "acc", "eq": 42}')
    search.add_argument("--alphabet", default="0123456789", help="bytes to branch on at each read")
    search.add_argument("--max-input", type=int, default=8, help="input length cap (default 8)")
    search.add_argument("--visited-cap", type=int, default=20000, help="states to expand before giving up")
    search.add_argument("--max-steps", type=int, default=10000, help="hard instruction cap per state")
    search.set_defaults(func=cmd_search)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        payload = args.func(args)
    except (VmError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
