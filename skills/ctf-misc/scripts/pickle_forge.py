#!/usr/bin/env python3
"""Build, disassemble and allowlist-check pickle opcode streams (Python 3 stdlib only).

The disassembler is a static byte walker over an opcode table: this helper never
imports pickle and never calls pickle.loads, so hostile input is never executed.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import struct
import sys

NONE = "none"
U1, U2, U4, U8, I4, F8 = "u1", "u2", "u4", "u8", "i4", "f8"
LINE, LINE2 = "line", "line2"
S1, S4, S8 = "str1", "str4", "str8"
B1, B4, B8 = "bytes1", "bytes4", "bytes8"
L1, L4 = "l1", "l4"
WIDTH = {U1: 1, U2: 2, U4: 4, U8: 8, S1: 1, S4: 4, S8: 8, B1: 1, B4: 4, B8: 8, L1: 1, L4: 4}

_TABLE = (
    ("(", "MARK", NONE),
    (".", "STOP", NONE),
    ("0", "POP", NONE),
    ("1", "POP_MARK", NONE),
    ("2", "DUP", NONE),
    ("F", "FLOAT", LINE),
    ("I", "INT", LINE),
    ("J", "BININT", I4),
    ("K", "BININT1", U1),
    ("L", "LONG", LINE),
    ("M", "BININT2", U2),
    ("N", "NONE", NONE),
    ("P", "PERSID", LINE),
    ("Q", "BINPERSID", NONE),
    ("R", "REDUCE", NONE),
    ("S", "STRING", LINE),
    ("T", "BINSTRING", S4),
    ("U", "SHORT_BINSTRING", S1),
    ("V", "UNICODE", LINE),
    ("X", "BINUNICODE", S4),
    ("a", "APPEND", NONE),
    ("b", "BUILD", NONE),
    ("c", "GLOBAL", LINE2),
    ("d", "DICT", NONE),
    ("}", "EMPTY_DICT", NONE),
    ("e", "APPENDS", NONE),
    ("g", "GET", LINE),
    ("h", "BINGET", U1),
    ("i", "INST", LINE2),
    ("j", "LONG_BINGET", U4),
    ("l", "LIST", NONE),
    ("]", "EMPTY_LIST", NONE),
    ("o", "OBJ", NONE),
    ("p", "PUT", LINE),
    ("q", "BINPUT", U1),
    ("r", "LONG_BINPUT", U4),
    ("s", "SETITEM", NONE),
    ("t", "TUPLE", NONE),
    (")", "EMPTY_TUPLE", NONE),
    ("u", "SETITEMS", NONE),
    ("G", "BINFLOAT", F8),
    ("\x80", "PROTO", U1),
    ("\x81", "NEWOBJ", NONE),
    ("\x82", "EXT1", U1),
    ("\x83", "EXT2", U2),
    ("\x84", "EXT4", U4),
    ("\x85", "TUPLE1", NONE),
    ("\x86", "TUPLE2", NONE),
    ("\x87", "TUPLE3", NONE),
    ("\x88", "NEWTRUE", NONE),
    ("\x89", "NEWFALSE", NONE),
    ("\x8a", "LONG1", L1),
    ("\x8b", "LONG4", L4),
    ("\x8c", "SHORT_BINUNICODE", S1),
    ("\x8d", "BINUNICODE8", S8),
    ("\x8e", "BINBYTES8", B8),
    ("\x8f", "EMPTY_SET", NONE),
    ("\x90", "ADDITEMS", NONE),
    ("\x91", "FROZENSET", NONE),
    ("\x92", "NEWOBJ_EX", NONE),
    ("\x93", "STACK_GLOBAL", NONE),
    ("\x94", "MEMOIZE", NONE),
    ("\x95", "FRAME", U8),
    ("\x96", "BYTEARRAY8", B8),
    ("\x97", "NEXT_BUFFER", NONE),
    ("\x98", "READONLY_BUFFER", NONE),
    ("B", "BINBYTES", B4),
    ("C", "SHORT_BINBYTES", B1),
)
OPCODES = {char: (name, kind) for char, name, kind in _TABLE}
BY_NAME = {name: (char, kind) for char, name, kind in _TABLE}
FRAMING = ("PROTO", "FRAME", "STOP")
MARK = object()
UNKNOWN = object()


class PickleError(ValueError):
    """Raised for malformed input or an unusable opcode program."""


def _take(data: bytes, pos: int, size: int, what: str) -> tuple[bytes, int]:
    if size < 0 or pos + size > len(data):
        raise PickleError(f"truncated {what} payload at offset {pos}")
    return data[pos : pos + size], pos + size


def _read_line(data: bytes, pos: int) -> tuple[str, int]:
    end = data.find(b"\n", pos)
    if end < 0:
        raise PickleError(f"unterminated text argument at offset {pos}")
    return data[pos:end].decode("utf-8", "backslashreplace"), end + 1


def _decode_arg(kind: str, data: bytes, pos: int) -> tuple[object, int]:
    if kind == NONE:
        return None, pos
    if kind in (U1, U2, U4, U8):
        raw, pos = _take(data, pos, WIDTH[kind], kind)
        return int.from_bytes(raw, "little"), pos
    if kind == I4:
        raw, pos = _take(data, pos, 4, kind)
        return struct.unpack("<i", raw)[0], pos
    if kind == F8:
        raw, pos = _take(data, pos, 8, kind)
        return struct.unpack(">d", raw)[0], pos
    if kind == LINE:
        return _read_line(data, pos)
    if kind == LINE2:
        first, pos = _read_line(data, pos)
        second, pos = _read_line(data, pos)
        return [first, second], pos
    if kind in WIDTH:
        if kind in (S1, B1, L1):
            head, pos = _take(data, pos, 1, kind)
            length = head[0]
        else:
            head, pos = _take(data, pos, WIDTH[kind], kind + " length")
            length = int.from_bytes(head, "little")
        raw, pos = _take(data, pos, length, kind)
        if kind in (S1, S4, S8):
            return raw.decode("utf-8", "backslashreplace"), pos
        if kind in (B1, B4, B8):
            return raw.hex(), pos
        return int.from_bytes(raw, "little", signed=True), pos
    raise PickleError(f"unsupported argument kind {kind}")


def _int_arg(name: str, arg: object) -> int:
    if isinstance(arg, bool) or not isinstance(arg, int):
        raise PickleError(f"{name} needs an integer argument")
    return arg


def _bytes_arg(name: str, arg: object) -> bytes:
    if isinstance(arg, str):
        try:
            return bytes.fromhex(arg)
        except ValueError as exc:
            raise PickleError(f"{name} hex argument is invalid: {exc}") from exc
    if isinstance(arg, list) and all(
        isinstance(item, int) and not isinstance(item, bool) and 0 <= item < 256 for item in arg
    ):
        return bytes(arg)
    raise PickleError(f"{name} needs a hex string or a list of byte values")


def _signed_bytes(value: int) -> bytes:
    width = 1
    while True:
        try:
            return value.to_bytes(width, "little", signed=True)
        except OverflowError:
            width += 1


def _length_prefix(name: str, length: int, width: int) -> bytes:
    if not 0 <= length < (1 << (8 * width)):
        raise PickleError(f"{name} payload of {length} bytes does not fit a {width}-byte length")
    return length.to_bytes(width, "little")


def _encode_arg(name: str, kind: str, arg: object) -> bytes:
    if kind == NONE:
        if arg is not None:
            raise PickleError(f"{name} takes no argument")
        return b""
    if kind in (U1, U2, U4, U8):
        value = _int_arg(name, arg)
        width = WIDTH[kind]
        if not 0 <= value < (1 << (8 * width)):
            raise PickleError(f"{name} argument out of range: {value}")
        return value.to_bytes(width, "little")
    if kind == I4:
        value = _int_arg(name, arg)
        if not -(1 << 31) <= value < (1 << 31):
            raise PickleError(f"{name} argument out of range: {value}")
        return struct.pack("<i", value)
    if kind == F8:
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise PickleError(f"{name} needs a numeric argument")
        return struct.pack(">d", float(arg))
    if kind == LINE:
        text = arg if isinstance(arg, str) else str(arg)
        if "\n" in text:
            raise PickleError(f"{name} argument must be a single line")
        return text.encode("utf-8") + b"\n"
    if kind == LINE2:
        if not isinstance(arg, (list, tuple)) or len(arg) != 2:
            raise PickleError(f"{name} needs a two-line [module, name] argument")
        parts = []
        for part in arg:
            if not isinstance(part, str) or "\n" in part:
                raise PickleError(f"{name} needs two newline-free strings")
            parts.append(part.encode("utf-8") + b"\n")
        return b"".join(parts)
    if kind in (S1, S4, S8, B1, B4, B8):
        if kind in (S1, S4, S8):
            if not isinstance(arg, str):
                raise PickleError(f"{name} needs a string argument")
            payload = arg.encode("utf-8")
        else:
            payload = _bytes_arg(name, arg)
        return _length_prefix(name, len(payload), WIDTH[kind]) + payload
    if kind in (L1, L4):
        payload = _signed_bytes(_int_arg(name, arg))
        return _length_prefix(name, len(payload), WIDTH[kind]) + payload
    raise PickleError(f"unsupported argument kind {kind}")


def _encode(name: str, arg: object) -> bytes:
    entry = BY_NAME.get(name)
    if entry is None:
        raise PickleError(f"unknown opcode name: {name}")
    char, kind = entry
    return char.encode("latin-1") + _encode_arg(name, kind, arg)


def normalize_program(program: object) -> list[tuple[str, object]]:
    if not isinstance(program, list):
        raise PickleError("program must be a JSON list of opcodes")
    ops: list[tuple[str, object]] = []
    for index, item in enumerate(program):
        if isinstance(item, str):
            name, arg = item, None
        elif isinstance(item, (list, tuple)) and item and isinstance(item[0], str):
            if len(item) > 2:
                raise PickleError(f"program[{index}] must be [name] or [name, arg]")
            name = item[0]
            arg = item[1] if len(item) == 2 else None
        else:
            raise PickleError(f"program[{index}] must be an opcode name or [name, arg]")
        name = name.upper()
        if name in FRAMING:
            raise PickleError(f"{name} is framing that build adds itself; drop it from the program")
        ops.append((name, arg))
    if not ops:
        raise PickleError("program is empty")
    return ops


def assemble(program: object, protocol: int = 2) -> bytes:
    if isinstance(protocol, bool) or not isinstance(protocol, int) or not 0 <= protocol <= 5:
        raise PickleError("protocol must be an integer 0..5")
    body = b"".join(_encode(name, arg) for name, arg in normalize_program(program))
    if protocol == 0:
        return body + b"."
    head = b"\x80" + bytes([protocol])
    if protocol >= 4:
        framed = body + b"."
        return head + b"\x95" + len(framed).to_bytes(8, "little") + framed
    return head + body + b"."


def disassemble(data: bytes) -> tuple[list[dict], int]:
    ops: list[dict] = []
    pos = 0
    while pos < len(data):
        start = pos
        entry = OPCODES.get(chr(data[pos]))
        if entry is None:
            raise PickleError(f"unknown opcode 0x{data[pos]:02x} at offset {start}")
        name, kind = entry
        pos += 1
        arg, pos = _decode_arg(kind, data, pos)
        ops.append({"offset": start, "opcode": name, "arg": arg})
        if name == "STOP":
            return ops, len(data) - pos
    return ops, 0


def _top(stack: list) -> object:
    return stack[-1] if stack else UNKNOWN


def _pop(stack: list) -> object:
    return stack.pop() if stack else UNKNOWN


def _pop_mark(stack: list) -> None:
    while stack:
        if stack.pop() is MARK:
            return


def scan_callables(data: bytes) -> list[dict]:
    ops, _trailing = disassemble(data)
    stack: list = []
    memo: dict = {}
    refs: list[dict] = []
    string_ops = (
        "SHORT_BINUNICODE",
        "BINUNICODE",
        "BINUNICODE8",
        "UNICODE",
        "SHORT_BINSTRING",
        "BINSTRING",
        "STRING",
    )
    for op in ops:
        name = op["opcode"]
        if name == "GLOBAL":
            module, attr = op["arg"]
            refs.append({"offset": op["offset"], "opcode": name, "target": f"{module}.{attr}"})
            stack.append(UNKNOWN)
        elif name == "INST":
            module, attr = op["arg"]
            refs.append({"offset": op["offset"], "opcode": name, "target": f"{module}.{attr}"})
            _pop_mark(stack)
            stack.append(UNKNOWN)
        elif name in string_ops:
            stack.append(op["arg"])
        elif name == "STACK_GLOBAL":
            attr = _pop(stack)
            module = _pop(stack)
            if isinstance(module, str) and isinstance(attr, str):
                target: str | None = f"{module}.{attr}"
            else:
                target = None
            refs.append({"offset": op["offset"], "opcode": name, "target": target})
            stack.append(UNKNOWN)
        elif name == "MEMOIZE":
            memo[len(memo)] = _top(stack)
        elif name in ("BINPUT", "PUT", "LONG_BINPUT"):
            memo[op["arg"]] = _top(stack)
        elif name in ("BINGET", "GET", "LONG_BINGET"):
            stack.append(memo.get(op["arg"], UNKNOWN))
        elif name == "MARK":
            stack.append(MARK)
        elif name == "POP":
            _pop(stack)
        elif name == "POP_MARK":
            _pop_mark(stack)
        elif name == "DUP":
            stack.append(_top(stack))
        elif name in ("TUPLE", "LIST", "DICT"):
            _pop_mark(stack)
            stack.append(UNKNOWN)
        elif name in ("TUPLE1", "TUPLE2", "TUPLE3"):
            for _ in range(int(name[-1])):
                _pop(stack)
            stack.append(UNKNOWN)
        elif name in ("APPEND", "BUILD"):
            _pop(stack)
        elif name in ("APPENDS", "SETITEMS", "ADDITEMS"):
            _pop_mark(stack)
        elif name == "SETITEM":
            _pop(stack)
            _pop(stack)
        elif name in ("REDUCE", "NEWOBJ"):
            _pop(stack)
            _pop(stack)
            stack.append(UNKNOWN)
        elif name == "NEWOBJ_EX":
            for _ in range(3):
                _pop(stack)
            stack.append(UNKNOWN)
        elif name in ("PROTO", "FRAME", "STOP", "READONLY_BUFFER"):
            continue
        else:
            stack.append(UNKNOWN)
    return refs


def _matches(target: str, allowed: list[str]) -> bool:
    for entry in allowed:
        if entry == "*" or entry == target:
            return True
        if entry.endswith(".*") and target.startswith(entry[:-1]):
            return True
    return False


def _read_bytes(source: str) -> bytes:
    if source == "-":
        return sys.stdin.buffer.read()
    path = pathlib.Path(source)
    if not path.is_file():
        raise PickleError(f"file not found: {path}")
    return path.read_bytes()


def _read_json(source: str) -> object:
    text = sys.stdin.read() if source == "-" else None
    if text is None:
        path = pathlib.Path(source)
        if not path.is_file():
            raise PickleError(f"file not found: {path}")
        text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise PickleError(f"invalid JSON in {source}: {exc}") from exc


def _allowed_list(document: object) -> list[str]:
    if isinstance(document, dict):
        document = document.get("allowed")
    if not isinstance(document, list) or not all(isinstance(item, str) for item in document):
        raise PickleError('allowed-callables JSON must be a list of strings or {"allowed": [...]}')
    return list(document)


def _emit(payload: dict) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def cmd_build(args: argparse.Namespace) -> int:
    document = _read_json(args.program)
    protocol = args.protocol
    if isinstance(document, dict):
        program = document.get("program")
        if protocol is None:
            protocol = document.get("protocol", 2)
    else:
        program = document
    data = assemble(program, 2 if protocol is None else protocol)
    if args.out:
        pathlib.Path(args.out).write_bytes(data)
    ops, trailing = disassemble(data)
    _emit(
        {
            "ok": True,
            "protocol": 2 if protocol is None else protocol,
            "length": len(data),
            "bytes_hex": data.hex(),
            "ops": ops,
            "trailing_bytes": trailing,
            "out": args.out,
        }
    )
    return 0


def cmd_disasm(args: argparse.Namespace) -> int:
    data = _read_bytes(args.pickle)
    ops, trailing = disassemble(data)
    _emit({"ok": True, "length": len(data), "ops": ops, "trailing_bytes": trailing})
    return 0


def cmd_allowlist(args: argparse.Namespace) -> int:
    data = _read_bytes(args.pickle)
    allowed = _allowed_list(_read_json(args.allowed))
    entries = []
    blocked = []
    for ref in scan_callables(data):
        target = ref["target"]
        permitted = target is not None and _matches(target, allowed)
        entries.append(
            {
                "offset": ref["offset"],
                "opcode": ref["opcode"],
                "target": target,
                "allowed": permitted,
            }
        )
        if not permitted:
            blocked.append(target)
    _emit(
        {
            "ok": not blocked,
            "length": len(data),
            "allowed": allowed,
            "callables": entries,
            "blocked": blocked,
        }
    )
    return 0 if not blocked else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pickle_forge.py",
        description="Build, disassemble and allowlist-check pickle opcodes without unpickling.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="Assemble a pickle from a JSON opcode program")
    build.add_argument("--program", required=True, help="JSON program file, or - for stdin")
    build.add_argument("--protocol", type=int, default=None, help="Pickle protocol 0..5 (default: 2)")
    build.add_argument("--out", default=None, help="Optional path for the assembled pickle bytes")
    build.set_defaults(handler=cmd_build)

    disasm = sub.add_parser("disasm", help="Walk a pickle file and print opcode, arg and offset")
    disasm.add_argument("--pickle", required=True, help="Pickle file to walk, or - for stdin")
    disasm.set_defaults(handler=cmd_disasm)

    allow = sub.add_parser("allowlist", help="Report GLOBAL/STACK_GLOBAL targets against an allowlist")
    allow.add_argument("--pickle", required=True, help="Pickle file to scan, or - for stdin")
    allow.add_argument("--allowed", required=True, help='JSON list of callables (entries may end in ".*")')
    allow.set_defaults(handler=cmd_allowlist)

    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except (PickleError, OSError) as exc:
        _emit({"ok": False, "error": str(exc)})
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
