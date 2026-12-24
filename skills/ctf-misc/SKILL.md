---
name: ctf-misc
description: MUST load before bash on an encoding, archive, font, MIDI, or constraint puzzle; bundles scripts/pickle_forge.py (pickle build, disasm, allowlist). Solves multi-layer encodings, ISBN/check-digit puzzles, archives and diffs, fonts, MIDI, QR/barcodes, and Z3/PySAT constraint models.
license: MIT
compatibility: python3 >= 3.10 (z3-solver, fonttools, mido, pillow, numpy), 7z, tar, diff, zbarimg, tesseract, jq; optional ImHex, CyberChef CLI, ciphey, pywhat, isbnlib, python-stdnum, schwifty, qrencode, dmtxread, cvc5, ortools, minizinc, python-sat, clingo, pulp, networkx.
metadata:
  category: misc
  version: "1.8.4-dev.1"
  upstream: "ljagiello/ctf-skills, Cristallin2006/DSH-CTF-Mode, Ehekatl & CTF Tooling Atlas (MIT)"
---

# CTF Miscellaneous, Encodings, Identifiers & Niche Puzzles

Use this skill narrowly for cross-domain encodings, identifier/check-digit puzzles, archives/binary records, niche formats (fonts, MIDI, XML/XPath, esolangs), constraint/SAT puzzles, and restricted-environment architecture reviews. Prefer dedicated skills (`ctf-stego`, `ctf-ppc`, `ctf-science`, `ctf-hardware`, `ctf-game-vm`, `ctf-cloud`, `ctf-crypto`) whenever a specialist domain fits.

**Start here.** The `skill` result prints `Base directory for this skill: <path>`; invoke the helper there in ONE bash call: `python3 "<base>/scripts/pickle_forge.py" {build,disasm,allowlist}` - e.g. `disasm --pickle p.pkl`, `build --program prog.json --out p.pkl`. Hand-craft bytes only when no subcommand matches.

## Step 1 — Multi-Layer Decoding & Archive/Byte Triage

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
python3 scripts/decode_chain.py <input-file-or-string>
7z l archive.zip 2>/dev/null || tar -tzf archive.tar.gz 2>/dev/null || true
diff -u file_a.txt file_b.txt 2>/dev/null || true
```

Check immediately:
- Base16/32/58/62/64/64url/85/91, URL/HTML/Unicode/UTF-8 bytes, ROT/Caesar/Atbash, binary/octal/decimal lists (`CyberChef`, `ciphey`, `BaseCrack`, `pywhat`, `dCode`).
- Archive member CRCs/sizes/timestamps (`zipfile.ZipInfo`), raw byte fields (`ImHex`, `Kaitai Struct`, `fq`, Python `struct`, `zlib.crc32`), and Unix epoch seconds vs. milliseconds.

## Step 2 — Route by Miscellaneous / Niche Scenario

| Scenario | Local & Online Tools | Reference Guide |
| :--- | :--- | :--- |
| Encodings, QR/barcodes, OCR, esolangs & array/golf languages | `scripts/decode_chain.py`, `CyberChef`, `ciphey`, `zbarimg`/`pyzbar`, `dmtxread`, `Tesseract`, **QRazyBox**, `cfunge`/`npiet`/`GolfScript`/`Jelly`/`05AB1E`/`APL`/`J`/`Shakespeare`/`Chef`/`INTERCAL`, **tio.run**, **esolangs.org** | [references/encodings-audio-and-constraints.md](references/encodings-audio-and-constraints.md) |
| Service formats solver text into a filename or message (`str.format`, `%`, `string.Template`) | `python3` field-traversal probes (`{obj.__init__.__globals__[FLAG]}`), `string.Template` idpattern checks, forced-`OSError` echo | [references/niche-formats-and-records.md](references/niche-formats-and-records.md) |
| Archives, `diff`, `ImHex`, `struct`/`CRC-32`, timestamps, XML/XPath, fonts, MIDI, ISBN/identifiers & trivia | `7z`, `tar`, `ZipInfo`, `ImHex`, `fontTools` (`ttx`), `mido`, `isbnlib`, `python-stdnum`, `schwifty` (ISBN/GS1/Luhn/IBAN/VIN/IMEI/MRZ), **OpenLibrary**/**ISBNdb**/**WorldCat**/**OEIS** | [references/niche-formats-and-records.md](references/niche-formats-and-records.md) |
| Constraint/SAT/ASP/LP puzzles | `z3`, `cvc5`, `OR-Tools`, `MiniZinc` (`Gecode`/`Chuffed`), `PySAT` (`CaDiCaL`/`kissat`), `Prolog`/`clingo`, `PuLP`/`cvxpy`, `python-constraint`, `networkx` | [references/encodings-audio-and-constraints.md](references/encodings-audio-and-constraints.md) |
| Restricted interpreter (Pyjail/Bashjail/JS-jail), seccomp, sandbox boundary audits | `ctf-jail` skill, `seccomp-tools`, **GTFOBins**/**LOLBAS** | Route to `ctf-jail` |

## Step 3 — Handoff Boundaries

- Route algorithmic time-limit puzzles to `ctf-ppc`, scientific/bio/quantum files to `ctf-science`, image/audio stego to `ctf-stego`, RF/firmware/Verilog to `ctf-hardware`, Game Boy/Unity/custom VMs to `ctf-game-vm`, Docker/K8s to `ctf-cloud`, and interpreter/sandbox jails to `ctf-jail`.

## Checkpoint discipline
- Use `scripts/pickle_forge.py` for pickle opcode construction, disassembly and allowlist modelling before crafting bytes by hand: `build`, `disasm` and `allowlist`.
- Persist the decoded layer chain and every intermediate plaintext to `out/` as you go; a candidate written early survives a timeout.

## References & Helpers

- [references/encodings-audio-and-constraints.md](references/encodings-audio-and-constraints.md) — Alphabet fingerprinting, QR repair, OCR, esolangs/golf languages, `z3`/`MiniZinc`/`PySAT`/`clingo`/`PuLP` modeling, and sandbox boundary checks.
- [references/niche-formats-and-records.md](references/niche-formats-and-records.md) — `7z`/`ZipInfo`, `ImHex`/`struct`/`CRC-32`, Unix timestamps, Unicode, XML XPath, `fontTools`, MIDI (`mido`), and ISBN/check-digit/bibliographic validation.
- [scripts/decode_chain.py](scripts/decode_chain.py) — Bounded multi-layer encoding detector and decoder (Python 3 stdlib).
- [scripts/pickle_forge.py](scripts/pickle_forge.py) — Stdlib-only pickle opcode builder, static disassembler and GLOBAL/STACK_GLOBAL allowlist gate that never unpickles; e.g. `python3 scripts/pickle_forge.py disasm payload.pkl`.
