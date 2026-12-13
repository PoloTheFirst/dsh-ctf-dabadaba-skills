#!/usr/bin/env python3
"""Explicit-curve (SEC1/X9.62) EC helper: DER writer/reader, supersingular order, ECDSA acceptance.

Pure Python 3 integer arithmetic: no crypto libraries, no network, deterministic output.
`build` emits an RFC 5915 ECPrivateKey whose parameters are a SpecifiedECDomain, `parse` reads
that DER back, `order` returns #E = p + 1 for a j = 0 supersingular curve (a = 0, p % 3 == 2),
and `verify` runs the ECDSA verification equation (u1*G + u2*Q).x mod n == r.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

OID_PRIME_FIELD = "1.2.840.10045.1.1"


class EcError(ValueError):
    """Malformed parameters or a point that is not on the curve."""


def _len_bytes(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    body = n.to_bytes((n.bit_length() + 7) // 8, "big")
    if len(body) > 2:
        raise EcError("DER length exceeds 65535 bytes")
    return bytes([0x80 | len(body)]) + body


def _tlv(tag: int, body: bytes) -> bytes:
    return bytes([tag]) + _len_bytes(len(body)) + body


def _int(value: int) -> bytes:
    if value < 0:
        raise EcError("DER INTEGER cannot encode a negative value")
    body = value.to_bytes(max(1, (value.bit_length() + 7) // 8), "big")
    return _tlv(0x02, b"\x00" + body if body[0] & 0x80 else body)


def _octets(raw: bytes) -> bytes:
    return _tlv(0x04, raw)


def _bitstring(raw: bytes) -> bytes:
    return _tlv(0x03, b"\x00" + raw)


def _seq(*items: bytes) -> bytes:
    return _tlv(0x30, b"".join(items))


def _explicit(number: int, inner: bytes) -> bytes:
    return _tlv(0xA0 | number, inner)


def _oid(dotted: str) -> bytes:
    parts = [int(piece) for piece in dotted.split(".")]
    if len(parts) < 2:
        raise EcError("OID needs at least two arcs")
    body = bytes([40 * parts[0] + parts[1]])
    for arc in parts[2:]:
        chunk = [arc & 0x7F]
        arc >>= 7
        while arc:
            chunk.append(0x80 | (arc & 0x7F))
            arc >>= 7
        body += bytes(reversed(chunk))
    return _tlv(0x06, body)


def _field_element(value: int, width: int) -> bytes:
    return _octets(value.to_bytes(width, "big"))


def _point_bytes(x: int, y: int, width: int) -> bytes:
    return _octets(b"\x04" + x.to_bytes(width, "big") + y.to_bytes(width, "big"))


def point_add(
    left: tuple[int, int] | None,
    right: tuple[int, int] | None,
    a: int,
    p: int,
) -> tuple[int, int] | None:
    if left is None:
        return right
    if right is None:
        return left
    x1, y1 = left
    x2, y2 = right
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if left == right:
        if y1 == 0:
            return None
        slope = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (slope * slope - x1 - x2) % p
    return (x3, (slope * (x1 - x3) - y1) % p)


def point_mul(point: tuple[int, int] | None, scalar: int, a: int, p: int) -> tuple[int, int] | None:
    result: tuple[int, int] | None = None
    addend = point
    while scalar > 0:
        if scalar & 1:
            result = point_add(result, addend, a, p)
        addend = point_add(addend, addend, a, p)
        scalar >>= 1
    return result


def on_curve(x: int, y: int, a: int, b: int, p: int) -> bool:
    return 0 <= x < p and 0 <= y < p and (y * y - x * x * x - a * x - b) % p == 0


def coordinate_width(p: int, a: int, b: int) -> int:
    return max(1, max(p, a, b).bit_length() + 7 >> 3)


def specified_domain(p: int, a: int, b: int, gx: int, gy: int, n: int) -> bytes:
    width = coordinate_width(p, a, b)
    field_id = _seq(_oid(OID_PRIME_FIELD), _int(p))
    curve = _seq(_field_element(a, width), _field_element(b, width))
    return _seq(
        _int(1),
        field_id,
        curve,
        _point_bytes(gx, gy, width),
        _int(n),
        _int(1),
    )


def ec_private_key(p: int, a: int, b: int, gx: int, gy: int, n: int, d: int) -> tuple[bytes, tuple[int, int]]:
    if p <= 3 or n <= 0:
        raise EcError("p and n must be positive")
    if not on_curve(gx, gy, a, b, p):
        raise EcError("base point is not on the curve")
    if not 0 < d < n:
        raise EcError("private key d must satisfy 0 < d < n")
    width = coordinate_width(p, a, b)
    public = point_mul((gx, gy), d, a, p)
    if public is None:
        raise EcError("public key is the point at infinity")
    der = _seq(
        _int(1),
        _octets(d.to_bytes(width, "big")),
        _explicit(0, specified_domain(p, a, b, gx, gy, n)),
        _explicit(
            1, _bitstring(b"\x04" + public[0].to_bytes(width, "big") + public[1].to_bytes(width, "big"))
        ),
    )
    return der, public


def _read(buf: bytes, offset: int) -> tuple[int, bytes, int]:
    if offset + 2 > len(buf):
        raise EcError(f"truncated DER tag/length at offset {offset}")
    tag = buf[offset]
    length = buf[offset + 1]
    cursor = offset + 2
    if length & 0x80:
        count = length & 0x7F
        if count == 0 or cursor + count > len(buf):
            raise EcError(f"bad DER length at offset {offset}")
        length = int.from_bytes(buf[cursor : cursor + count], "big")
        cursor += count
    end = cursor + length
    if end > len(buf):
        raise EcError(f"DER value overruns the buffer at offset {offset}")
    return tag, buf[cursor:end], end


def _expect(want: int, got: int, where: str) -> None:
    if got != want:
        raise EcError(f"{where}: expected tag 0x{want:02x}, found 0x{got:02x}")


def parse_ec_private_key(der: bytes) -> dict[str, int]:
    tag, body, end = _read(der, 0)
    _expect(0x30, tag, "ECPrivateKey")
    if end != len(der):
        raise EcError("trailing bytes after ECPrivateKey")
    tag, version, offset = _read(body, 0)
    _expect(0x02, tag, "ECPrivateKey.version")
    if int.from_bytes(version, "big") != 1:
        raise EcError("unsupported ECPrivateKey version")
    tag, d_bytes, offset = _read(body, offset)
    _expect(0x04, tag, "ECPrivateKey.privateKey")
    tag, params, offset = _read(body, offset)
    _expect(0xA0, tag, "ECPrivateKey.parameters")
    public: tuple[int, int] | None = None
    if offset != len(body):
        tag, wrapper, offset = _read(body, offset)
        _expect(0xA1, tag, "ECPrivateKey.publicKey")
        if offset != len(body):
            raise EcError("trailing ECPrivateKey field")
        tag, bits, end = _read(wrapper, 0)
        _expect(0x03, tag, "ECPrivateKey.publicKey")
        if end != len(wrapper):
            raise EcError("trailing bytes in publicKey")
        if len(bits) < 3 or bits[0] != 0x00 or bits[1] != 0x04 or (len(bits) - 2) % 2:
            raise EcError("publicKey must be an uncompressed 0x04 BIT STRING")
        half = (len(bits) - 2) // 2
        public = (int.from_bytes(bits[2 : 2 + half], "big"), int.from_bytes(bits[2 + half :], "big"))
    tag, domain, _ = _read(params, 0)
    _expect(0x30, tag, "SpecifiedECDomain")

    tag, _, cursor = _read(domain, 0)
    _expect(0x02, tag, "SpecifiedECDomain.version")
    tag, field_id, cursor = _read(domain, cursor)
    _expect(0x30, tag, "FieldID")
    tag, oid, inner = _read(field_id, 0)
    _expect(0x06, tag, "FieldID.fieldType")
    if oid != bytes([0x2A, 0x86, 0x48, 0xCE, 0x3D, 0x01, 0x01]):
        raise EcError("only the prime field 1.2.840.10045.1.1 is supported")
    tag, p_bytes, _ = _read(field_id, inner)
    _expect(0x02, tag, "FieldID.p")
    tag, curve, cursor = _read(domain, cursor)
    _expect(0x30, tag, "Curve")
    tag, a_bytes, inner = _read(curve, 0)
    _expect(0x04, tag, "Curve.a")
    tag, b_bytes, _ = _read(curve, inner)
    _expect(0x04, tag, "Curve.b")
    tag, base, cursor = _read(domain, cursor)
    _expect(0x04, tag, "SpecifiedECDomain.base")
    tag, order_bytes, _ = _read(domain, cursor)
    _expect(0x02, tag, "SpecifiedECDomain.order")
    if len(base) < 3 or base[0] != 0x04:
        raise EcError("base point must use the uncompressed 0x04 encoding")
    half = (len(base) - 1) // 2
    if len(base) != 2 * half + 1:
        raise EcError("uncompressed base point has an odd coordinate split")
    fields = {
        "p": int.from_bytes(p_bytes, "big"),
        "a": int.from_bytes(a_bytes, "big"),
        "b": int.from_bytes(b_bytes, "big"),
        "gx": int.from_bytes(base[1 : 1 + half], "big"),
        "gy": int.from_bytes(base[1 + half :], "big"),
        "n": int.from_bytes(order_bytes, "big"),
        "d": int.from_bytes(d_bytes, "big"),
    }
    if public is not None:
        fields["qx"], fields["qy"] = public
    return fields


def cmd_build(args: argparse.Namespace) -> dict:
    der, public = ec_private_key(args.p, args.a, args.b, args.gx, args.gy, args.n, args.d)
    payload = {
        "der_hex": der.hex(),
        "der_len": len(der),
        "public_key": {"x": public[0], "y": public[1]},
    }
    if args.out:
        pathlib.Path(args.out).write_bytes(der)
        payload["written"] = str(args.out)
    return payload


def cmd_parse(args: argparse.Namespace) -> dict:
    raw = pathlib.Path(args.der).read_bytes()
    fields = parse_ec_private_key(raw)
    fields["der_len"] = len(raw)
    return fields


def cmd_order(args: argparse.Namespace) -> dict:
    if args.a != 0:
        raise EcError("the p + 1 shortcut needs j = 0 (a = 0); count the group instead")
    if args.p % 3 != 2:
        raise EcError("the p + 1 shortcut needs p % 3 == 2")
    if not on_curve(args.gx, args.gy, args.a, args.b, args.p):
        raise EcError("base point is not on the curve")
    return {
        "p": args.p,
        "p_mod_3": args.p % 3,
        "a": args.a,
        "b": args.b,
        "on_curve": True,
        "order": args.p + 1,
        "base": {"x": args.gx, "y": args.gy},
    }


def cmd_verify(args: argparse.Namespace) -> dict:
    p, a, b, n = args.p, args.a, args.b, args.n
    if n <= 0:
        raise EcError("n must be positive")
    if not on_curve(args.gx, args.gy, a, b, p):
        raise EcError("base point is not on the curve")
    if args.d is not None:
        if not args.d > 0:
            raise EcError("d must be positive")
        public = point_mul((args.gx, args.gy), args.d, a, p)
        if public is None:
            raise EcError("public key is the point at infinity")
    else:
        if args.qx is None or args.qy is None:
            raise EcError("pass either --d or both --qx and --qy")
        public = (args.qx, args.qy)
        if not on_curve(public[0], public[1], a, b, p):
            raise EcError("public key is not on the curve")
    result = {"r": args.r, "s": args.s, "z": args.z, "accepted": False}
    if not 0 < args.r < n or not 0 < args.s < n:
        result["reason"] = "r or s outside 1..n-1"
        return result
    w = pow(args.s, -1, n)
    u1 = args.z * w % n
    u2 = args.r * w % n
    point = point_add(point_mul((args.gx, args.gy), u1, a, p), point_mul(public, u2, a, p), a, p)
    if point is None:
        result["reason"] = "u1*G + u2*Q is the point at infinity"
        return result
    result.update({"u1": u1, "u2": u2, "x": point[0], "x_mod_n": point[0] % n})
    result["accepted"] = point[0] % n == args.r
    result["reason"] = "x mod n matches r" if result["accepted"] else "x mod n differs from r"
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Explicit-curve EC helper: SEC1 DER, supersingular order, ECDSA acceptance.",
        epilog=(
            "Example: python3 der_ec.py build --p 17 --a 0 --b 1 --gx 6 --gy 8 --n 18 --d 5 --out key.der\n"
            "Output is JSON on stdout; diagnostics go to stderr and set a non-zero exit code."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="emit a SpecifiedECDomain private-key DER")
    for name, help_text in (
        ("p", "prime modulus"),
        ("a", "curve coefficient a"),
        ("b", "curve coefficient b"),
        ("gx", "base point x"),
        ("gy", "base point y"),
        ("n", "group order"),
        ("d", "private scalar"),
    ):
        build.add_argument("--" + name, type=int, required=True, help=help_text)
    build.add_argument("--out", help="write the raw DER to this path")
    build.set_defaults(func=cmd_build)

    parse = sub.add_parser("parse", help="decode a DER file written by build")
    parse.add_argument("--der", required=True, help="path to the DER file")
    parse.set_defaults(func=cmd_parse)

    order = sub.add_parser("order", help="return #E = p + 1 for a = 0 and p %% 3 == 2")
    order.add_argument("--p", type=int, required=True, help="prime modulus")
    order.add_argument("--a", type=int, default=0, help="curve coefficient a (must be 0)")
    order.add_argument("--b", type=int, required=True, help="curve coefficient b")
    order.add_argument("--gx", type=int, required=True, help="base point x")
    order.add_argument("--gy", type=int, required=True, help="base point y")
    order.set_defaults(func=cmd_order)

    verify = sub.add_parser("verify", help="run the ECDSA verification equation")
    for name, help_text in (
        ("p", "prime modulus"),
        ("a", "curve coefficient a"),
        ("b", "curve coefficient b"),
        ("gx", "base point x"),
        ("gy", "base point y"),
        ("n", "group order"),
        ("r", "signature r"),
        ("s", "signature s"),
        ("z", "message hash as an integer"),
    ):
        verify.add_argument("--" + name, type=int, required=True, help=help_text)
    verify.add_argument("--d", type=int, help="private scalar, used to derive Q")
    verify.add_argument("--qx", type=int, help="public key x (with --qy instead of --d)")
    verify.add_argument("--qy", type=int, help="public key y (with --qx instead of --d)")
    verify.set_defaults(func=cmd_verify)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        payload = args.func(args)
    except (EcError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
