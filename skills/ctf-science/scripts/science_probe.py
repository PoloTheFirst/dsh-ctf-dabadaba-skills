#!/usr/bin/env python3
"""Read-only structure probe for scientific-data artifacts (Python 3 stdlib only)."""

import argparse
import gzip
import re
import struct
import sys
from pathlib import Path

HDF5 = b"\x89HDF\r\n\x1a\n"
LONG_VR = frozenset((b"OB", b"OW", b"OF", b"SQ", b"UT", b"UN"))
SMILES_ATOM = re.compile(r"\[[^\]]+\]|Br|Cl|[BCNOPSFIbcnops]")
KINDS = {
    "fa": "FASTA",
    "fasta": "FASTA",
    "fq": "FASTQ",
    "fastq": "FASTQ",
    "vcf": "VCF",
    "pdb": "PDB",
    "fits": "FITS",
    "dcm": "DICOM",
    "h5": "HDF5",
    "hdf5": "HDF5",
    "qasm": "OpenQASM",
    "smi": "SMILES",
}


def _u(data, offset, size):
    return int.from_bytes(data[offset : offset + size], "little")


def _load(path):
    raw = path.read_bytes()
    if raw[:2] != b"\x1f\x8b":
        return raw, raw
    try:
        return raw, gzip.decompress(raw[: 1 << 22])
    except (OSError, EOFError):
        return raw, b""


def probe_dicom(data):
    part10 = len(data) >= 132 and data[128:132] == b"DICM"
    start = 132 if part10 else 0
    if len(data) < start + 8:
        return None
    explicit = data[start + 4 : start + 6].isalpha() and data[start + 4 : start + 6].isupper()
    tags: list[tuple[int, int, int, int | None]] = []
    pos = start
    while pos + 8 <= len(data):
        group, elem = struct.unpack_from("<HH", data, pos)
        at = pos + 4
        if explicit:
            vr = data[at : at + 2]
            if vr in LONG_VR and at + 8 <= len(data):
                size, at = struct.unpack_from("<I", data, at + 4)[0], at + 8
            elif vr.isalpha():
                size, at = struct.unpack_from("<H", data, at + 2)[0], at + 4
            else:
                break
        else:
            size, at = struct.unpack_from("<I", data, at)[0], at + 4
        if size == 0xFFFFFFFF or size > len(data) - at:
            tags.append((group, elem, size, None))
            break
        tags.append((group, elem, size, at))
        pos = at + size
    good = [(g, e, s, at) for (g, e, s, at) in tags if at is not None]
    if len(good) < 3 or (not part10 and good[-1][3] + good[-1][2] < len(data) * 0.5):
        return None
    payload_end = good[-1][3]
    return [
        "preamble: " + ("DICM at offset 128" if part10 else "absent (raw dataset)"),
        "vr mode: " + ("explicit" if explicit else "implicit") + " little-endian",
        "tags: {} parsed, {} private, groups {}".format(
            len(tags),
            sum(t[0] % 2 for t in tags),
            ", ".join(f"0x{g:04x}" for g in sorted({t[0] for t in tags})[:6]),
        ),
        f"payload end: {payload_end + good[-1][2]} of {len(data)} bytes",
    ]


def probe_fasta(data):
    text = data.decode("utf-8", "replace")
    blocks = [block for block in re.split(r"^>", text, flags=re.M) if block.strip()]
    if not blocks:
        return None
    seqs = ["".join(block.partition("\n")[2].split()) for block in blocks]
    bases = "".join(seqs).upper()
    widths = sorted({len(line) for line in text.splitlines() if line and not line.startswith(">")})
    return [
        f"records: {len(blocks)}",
        f"residues: {len(bases)}",
        f"lengths: {min(map(len, seqs))}..{max(map(len, seqs))}",
        "line widths: " + (", ".join(map(str, widths[:6])) or "single line"),
        "alphabet: " + "".join(sorted(set(bases))),
    ]


def probe_fits(data):
    cards = [data[i : i + 80] for i in range(0, min(len(data), 2880), 80)]
    keys = {
        card[:8].decode("ascii", "replace").strip(): card[10:]
        .split(b"/")[0]
        .strip()
        .strip(b"' ")
        .decode("ascii", "replace")
        for card in cards
        if card[8:10] == b"= "
    }
    return [
        "header cards before END: {}".format(
            next((i for i, card in enumerate(cards) if card[:8].rstrip() == b"END"), len(cards))
        ),
        "BITPIX: {}".format(keys.get("BITPIX", "?")),
        "NAXIS: {}".format(keys.get("NAXIS", "?")),
    ]


def probe_hdf5(data):
    offset = next((spot for spot in (0, 512, 1024, 2048, 4096) if data[spot : spot + 8] == HDF5), None)
    if offset is None:
        return None
    version = data[offset + 8]
    if version in (0, 1):
        osz, lsz, eof = data[offset + 13], data[offset + 14], _u(data, offset + 40, data[offset + 13])
    else:
        osz, lsz, eof = data[offset + 9], data[offset + 10], _u(data, offset + 28, data[offset + 9])
    names, heap = [], data.find(b"HEAP", offset)
    if heap > 0 and data[heap + 4] == 0:
        size, addr = _u(data, heap + 8, lsz), _u(data, heap + 8 + 2 * lsz, osz)
        if 2 <= size <= 1 << 20 and addr + size <= len(data):
            names = [
                chunk.decode("ascii")
                for chunk in data[addr : addr + size].split(b"\x00")
                if 2 <= len(chunk) <= 64 and all(32 <= byte < 127 for byte in chunk)
            ]
    return [
        f"superblock: version {version} at offset {offset}, eof {eof}",
        f"sizes: offset {osz}, length {lsz}",
        "local heap names: " + (", ".join(dict.fromkeys(names))[:240] or "none parsed"),
    ]


def identify(path, data):
    if data[:8] == HDF5 or any(data[spot : spot + 8] == HDF5 for spot in (512, 1024, 2048, 4096)):
        return "HDF5", probe_hdf5(data)
    if data[:8].rstrip() in (b"SIMPLE", b"XTENSION"):
        return "FITS", probe_fits(data)
    facts = probe_dicom(data)
    if facts:
        return ("DICOM" if data[128:132] == b"DICM" else "DICOM (no Part 10 preamble)"), facts
    text = data.decode("utf-8", "replace")
    body = text.lstrip("\ufeff \t\r\n")
    if body.startswith(">"):
        return "FASTA", probe_fasta(data)
    if body.startswith("@"):
        lines = text.splitlines()
        reads = [
            lines[i + 1]
            for i in range(0, len(lines) - 3, 4)
            if lines[i].startswith("@") and lines[i + 2].startswith("+")
        ]
        if len(reads) > 1:
            lengths = [len(read) for read in reads]
            return "FASTQ", [
                f"reads: {len(reads)}",
                f"lengths: {min(lengths)}..{max(lengths)}",
            ]
    if body.startswith("##fileformat=VCF"):
        rows = [line for line in text.splitlines() if line and not line.startswith("#")]
        header = next((line for line in text.splitlines() if line.startswith("#CHROM")), "")
        return "VCF", [
            f"records: {len(rows)}",
            "samples: {}".format(max(0, len(header.split("\t")) - 9)),
        ]
    if body.startswith("OPENQASM"):
        return "OpenQASM", [
            "version: " + body.split(";")[0],
            "qubits: {}".format(sum(map(int, re.findall(r"(?:qreg|qubit)\s+\w+\[(\d+)\]", text)))),
        ]
    if body.startswith("InChI="):
        return "InChI", [
            "standard: " + str(body.startswith("InChI=1S/")),
            "layers: {}".format(body.count("/")),
        ]
    lines = text.splitlines()
    atoms = [line for line in lines if line.startswith(("ATOM  ", "HETATM"))]
    if atoms and any(
        line.startswith(("ATOM  ", "HETATM", "HEADER", "REMARK", "MODEL ")) for line in lines[:20]
    ):
        return "PDB", [
            f"atoms: {len(atoms)}",
            "HETATM: {}".format(sum(1 for line in atoms if line.startswith("HETATM"))),
        ]
    first = body.splitlines()[0] if body.splitlines() else ""
    tokens = SMILES_ATOM.findall(first)
    if len(tokens) >= 3 and len(first) <= 4096:
        return "SMILES", [f"length: {len(first)}", f"atom tokens: {len(tokens)}"]
    suffix = path.suffix.lower()
    if suffix in KINDS:
        return KINDS[suffix] + " (extension only)", ["reason: grammar inconclusive; suffix " + suffix]
    return "unknown", ["reason: no magic or grammar matched", f"size: {len(data)}"]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Identify scientific-data formats and print a structure summary (read-only, stdlib only)."
    )
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args(argv)
    for path in args.files:
        try:
            raw, data = _load(path)
        except OSError as exc:
            print(f"{path}: error: {exc}", file=sys.stderr)
            return 2
        name, facts = identify(path, data)
        print(f"== {path} ({len(raw)} bytes)")
        print(f"  format: {name}")
        for fact in facts:
            print("  " + fact)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
