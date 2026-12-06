# Encodings, Barcodes, Esoteric Alphabets & Constraints

## Quick Alphabet Fingerprint Table

| Character Set | Likely Encoding / Format |
| :--- | :--- |
| `[0-1\s]+` | Binary ASCII (7- or 8-bit) or Morse-like bit stream |
| `[0-9a-fA-F\s]+` | Hexadecimal (`bytes.fromhex`) |
| `[A-Z2-7=\s]+` | RFC 4648 Base32 |
| `[A-Za-z0-9+/=_-]+` | Base64 / URL-safe Base64 |
| `[1-9A-HJ-NP-Za-km-z]+` | Base58 (no `0`, `O`, `I`, `l`) |
| `[+-<>\[\].,]+` | Brainfuck |
| Only space, tab, newline | Whitespace language or trailing-whitespace stego |
| Zero-width Unicode (`\u200b`–`\u200f`) | Invisible Unicode steganography |

## QR & Visual Matrix Checks

- Missing quiet zone: pad a 4-module white border around the QR code before running `zbarimg`.
- Inverted colors: negate pixel intensities if finder squares are white on black.
- Corrupted Reed-Solomon blocks: inspect format-info mask bits and use standard QR error-correction tools (`qrazybox` methodology).

## Constraint Solving Hygiene (`z3`)

- Declare integer/bitvector domains explicitly (`0 <= x < N`) so the solver stays fast.
- For interactive game-theory servers, verify winning states mathematically on small board sizes before generalizing.

## Extended Esolangs, Constraint Solvers & Sandbox Boundary Audits (Atlas)

- **Esolangs & code-golf languages:** Identify syntax via **esolangs.org** and test safely in **tio.run** (`cfunge` Befunge, `npiet` Piet, `Brainfuck`/`Ook`, `Whitespace`, `Malbolge`, `Shakespeare`, `Chef`, `INTERCAL`, `GolfScript`, `Jelly`, `05AB1E`, `APL`, `J`, `K`).
- **Additional constraint & logic solvers:** `MiniZinc` (`Gecode`/`Chuffed`), `PySAT` (`CaDiCaL`/`kissat`/`CryptoMiniSat`), `Prolog` / `clingo` (ASP), `PuLP` / `cvxpy` (LP/MIP/convex), and `python-constraint`. Prefer modeling constraints over manual backtracking.
- **Restricted-environment architecture review:** Inspect allowed builtins, `seccomp-tools` filters, capabilities (`capsh --print`), mounts, inherited file descriptors (`/proc/self/fd`), and architectural reference catalogs (**GTFOBins**, **LOLBAS**) to identify policy gaps in authorized CTF sandbox puzzles.
