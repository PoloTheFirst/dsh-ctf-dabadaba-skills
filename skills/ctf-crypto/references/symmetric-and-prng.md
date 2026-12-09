# Symmetric Ciphers, CRC Models & PRNG Analysis

## Block & Stream Mode Checks

- **ECB detection:** Partition raw ciphertext into 16-byte (AES) or 8-byte (DES/Blowfish) chunks; duplicate blocks indicate deterministic ECB mode.
- **CBC properties:** Check whether IV is static, predictable, or reused as key (`IV == Key` allows key recovery from chosen-block decryption differentials).
- **CTR / OFB / ChaCha20 nonce reuse:** XORing two ciphertexts under identical `(key, nonce)` cancels the keystream (`C1 ^ C2 == P1 ^ P2`); apply crib-dragging or known-plaintext recovery.
  - N-way fixed-IV reuse without known plaintext: estimate each keystream byte as `k[i] = argmax_k sum_j log P(ct_j[i] ^ k)` over an English byte model, require a top1-top2 margin (about 2 nats or more) on every column, then gate on every one of the N lines decrypting to printable text.
  - Coverage gate for OFB/CTR: `len(recovered_stream)/len(target) < 1` means the tail is unreachable - `insufficient_handout`; fluent partial plaintext is not progress.
- **AES-GCM nonce reuse:** Identical nonce exposes the GHASH authentication key `H` via polynomial root finding in `GF(2^128)`.
- **Padding oracle contracts:** Distinguish block-boundary PKCS#7 validation responses (`16` bytes) from application-layer JSON/UTF-8 parsing errors.

## CRC & Linear Checksums

- CRC is affine over `GF(2)`: `CRC(A ^ B ^ C) = CRC(A) ^ CRC(B) ^ CRC(C)`.
- Verify polynomial, width, `init`, `refin`, `refout`, and `xorout` against at least three known `(input, crc)` pairs before solving linear constraints over `GF(2)`.

## PRNG State Analysis

- **LCG (`x_{i+1} = (a*x_i + c) mod m`):** Compute `t_i = x_{i+1} - x_i`; `m` divides `gcd(t_{i+2}*t_i - t_{i+1}^2)` across consecutive outputs.
- **MT19937 (Python `random`):** 624 consecutive 32-bit outputs completely determine internal state via invertible tempering steps.
- **Xorshift / LFSR:** Linear over `GF(2)`; recover recurrence polynomial with Berlekamp-Massey (`sagemath`).

### MT19937 Width>32 Draws

- A draw wider than 32 bits (`randrange(0, 2**256-1)`, `getrandbits(256)`) is emitted least-significant 32-bit word first, so clamping the state needs `'<8I'` per draw; big-endian `'>8I'` unpacking yields a state that predicts plausibly and then mismatches.
- Falsification test before trusting the clone: predict the next draw and compare - one mismatch means re-derive the word order, never tune the seed.

### Distance-Oracle Leaks

- An oracle returning `abs(pin - num)` inverts at the fixed point: send `pin = 0` and the difference is `num` itself; for a narrower range, send the maximum and the difference is `max - num`.
- Per-connection `random.Random()` means the leak must land in one session - reconnect and the state restarts, so keep one socket and collect every draw before solving.
- 624 raw `getrandbits(32)` draws fully determine MT19937: untemper each output, `setstate((3, tuple(state + [624]), None))`, then draw 625 is predictable. When the draw is clipped (`randrange(0, 1000)`) only the low bits survive - collect many and solve the truncated outputs instead of treating them as full words.

## CRC, Statistical PRNG & SAT/SMT Modeling (Atlas)

- **CRC parameter recovery & forgery:** `reveng` (`reveng -w 32 -s ...` recovers unknown CRC polynomial/init/xorout from sample pairs) and `pycrc` for verifying custom CRC widths.
- **Randomness & state analysis:** `Dieharder` and `PractRand` detect weak statistical randomness; `mt19937predictor` / `randcrack` clone MT19937 state after 624 32-bit outputs; Berlekamp-Massey recovers shortest LFSR feedback polynomials over GF(2) or GF(p).
- **SAT / CP / ASP solvers for custom ciphers:** Alongside `z3-solver`, use `PySAT` (`CaDiCaL`, `kissat`, `CryptoMiniSat` for native XOR clauses), `MiniZinc` (`Gecode`/`Chuffed`), or `clingo` when custom toy ciphers or round equations reduce to CNF/CP constraints.

## Shipped Pair Diffing

- **Known-plaintext pairs:** when the handout ships several size-matched plaintext/ciphertext pairs, XOR each pair to expose the position-keyed keystream, then reuse it on the unpaired file.
- Trap: attacking the key schedule before diffing the pairs the author already provided.
- Fallback: group files by size, XOR the matched pair, confirm the keystream repeats, then apply it to the target; standard library only.
- Verify: the decrypted file starts with the expected magic and the recovered text contains the flag.

## Group-Action Diffie-Hellman

- **Permutation group (`S_n`):** decompose the public base `g` into disjoint cycles; on a cycle of length `L`, `g^a` and `g^b` act as rotations, so their offsets give `a mod L` and `b mod L`. Multiply the two offsets modulo `L` and rotate by that amount to fix `g^(ab)` on the cycle — no discrete-log search, unlike integer groups.
- Reassemble `g^(ab)` across all cycles, then verify by re-deriving the key and re-encrypting against the shipped ciphertext.
