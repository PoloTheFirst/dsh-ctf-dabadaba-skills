---
name: ctf-misc
description: Solves cross-category CTF puzzles including multi-layer encodings, QR/barcodes, audio/visual ciphers, constraint-satisfaction (Z3/SAT), esoteric languages, and restricted interpreter/sandbox architecture puzzles. Use only when no primary domain skill applies.
license: MIT
compatibility: python3 >= 3.10 with z3-solver; optional zbarimg, qrencode, sox, jq.
metadata:
  category: misc
  version: "1.1.0"
  upstream: "ljagiello/ctf-skills & Cristallin2006/DSH-CTF-Mode (MIT, rewritten)"
---

# CTF Miscellaneous & Cross-Domain Puzzles

Use this skill narrowly for genuine miscellaneous or hybrid logic challenges. Prefer `ctf-crypto`, `ctf-forensics`, `ctf-hardware`, `ctf-reverse`, `ctf-web`, or `ctf-blockchain` whenever a challenge belongs to a primary specialty.

## Step 1 — Multi-Layer Encoding & Text Triage

Run the bundled bounded decoder chain on encoded strings or files:

```bash
python3 scripts/decode_chain.py <input-file-or-string>
```

Check immediately:
- Base encodings (`base16`/hex, `base32`, `base64`, `base85`/`ascii85`, `base58`), URL/HTML/Unicode escapes, ROT13/Caesar shifts, binary/octal/decimal ASCII lists.
- Zero-width Unicode characters (`U+200B`, `U+200C`, `U+200D`, `U+FEFF`), homoglyphs, and trailing whitespace encodings.

## Step 2 — Specialized Puzzle Tracks

Load [references/encodings-audio-and-constraints.md](references/encodings-audio-and-constraints.md):

1. **QR, Barcodes & Visual Grids:** Decode clean/inverted QR images (`zbarimg`), repair missing finder patterns or quiet zones, and inspect pixel-grid matrices with Python `PIL`/`numpy`.
2. **Constraint, Graph & Game Puzzles:** Model Sudoku-like grids, maze invariants, Nim/Sprague-Grundy games, or regex/arithmetic constraints cleanly with `z3` or deterministic dynamic programming.
3. **Restricted Interpreter / Sandbox Analysis (Pyjail / Bashjail):** Audit AST allowlists, builtin namespaces, attribute filters, and parser grammar rules conceptually to verify enforcement boundaries and identify missing validation controls.
4. **Esoteric Languages:** Identify Brainfuck, Whitespace, Piet, Malbolge, or JSFuck by character alphabet before writing or invoking an offline interpreter.

## Step 3 — Handoff Rules

- Move raw RF/SDR/IQ or logic-analyzer traces to `ctf-hardware`.
- Move PCAP/disk/memory/PNG-LSB challenges to `ctf-forensics`.

## References & Helpers

- [references/encodings-audio-and-constraints.md](references/encodings-audio-and-constraints.md) — Alphabet fingerprinting, QR/audio tricks, and `z3` puzzle patterns.
- [scripts/decode_chain.py](scripts/decode_chain.py) — Bounded multi-layer encoding detector and decoder (Python 3 stdlib).
