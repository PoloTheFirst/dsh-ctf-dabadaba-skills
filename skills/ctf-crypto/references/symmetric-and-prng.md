# Symmetric Ciphers, CRC Models & PRNG Analysis

## Block & Stream Mode Checks

- **ECB detection:** Partition raw ciphertext into 16-byte (AES) or 8-byte (DES/Blowfish) chunks; duplicate blocks indicate deterministic ECB mode.
- **CBC properties:** Check whether IV is static, predictable, or reused as key (`IV == Key` allows key recovery from chosen-block decryption differentials).
- **CTR / OFB / ChaCha20 nonce reuse:** XORing two ciphertexts under identical `(key, nonce)` cancels the keystream (`C1 ^ C2 == P1 ^ P2`); apply crib-dragging or known-plaintext recovery.
- **AES-GCM nonce reuse:** Identical nonce exposes the GHASH authentication key `H` via polynomial root finding in `GF(2^128)`.
- **Padding oracle contracts:** Distinguish block-boundary PKCS#7 validation responses (`16` bytes) from application-layer JSON/UTF-8 parsing errors.

## CRC & Linear Checksums

- CRC is affine over `GF(2)`: `CRC(A ^ B ^ C) = CRC(A) ^ CRC(B) ^ CRC(C)`.
- Verify polynomial, width, `init`, `refin`, `refout`, and `xorout` against at least three known `(input, crc)` pairs before solving linear constraints over `GF(2)`.

## PRNG State Analysis

- **LCG (`x_{i+1} = (a*x_i + c) mod m`):** Compute `t_i = x_{i+1} - x_i`; `m` divides `gcd(t_{i+2}*t_i - t_{i+1}^2)` across consecutive outputs.
- **MT19937 (Python `random`):** 624 consecutive 32-bit outputs completely determine internal state via invertible tempering steps.
- **Xorshift / LFSR:** Linear over `GF(2)`; recover recurrence polynomial with Berlekamp-Massey (`sagemath`).

## CRC, Statistical PRNG & SAT/SMT Modeling (Atlas)

- **CRC parameter recovery & forgery:** `reveng` (`reveng -w 32 -s ...` recovers unknown CRC polynomial/init/xorout from sample pairs) and `pycrc` for verifying custom CRC widths.
- **Randomness & state analysis:** `Dieharder` and `PractRand` detect weak statistical randomness; `mt19937predictor` / `randcrack` clone MT19937 state after 624 32-bit outputs; Berlekamp-Massey recovers shortest LFSR feedback polynomials over GF(2) or GF(p).
- **SAT / CP / ASP solvers for custom ciphers:** Alongside `z3-solver`, use `PySAT` (`CaDiCaL`, `kissat`, `CryptoMiniSat` for native XOR clauses), `MiniZinc` (`Gecode`/`Chuffed`), or `clingo` when custom toy ciphers or round equations reduce to CNF/CP constraints.
