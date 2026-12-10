# PRNG, Nonce & RSA Attack Ladder

Use when a challenge leaks outputs, reuses randomness, or hands you an RSA modulus with a story attached. Work the
ladder from cheapest test to most expensive.

## Recovering PRNG state

- **LCG** (`x' = a·x + c mod m`): three consecutive outputs give `a = (x3-x2)/(x2-x1) mod m` when the inverse exists;
  `c = x2 - a·x1`. With unknown `m`, differences of outputs share factors — take `gcd` of `t2² - t1·t3` style
  expressions. Truncated outputs need a lattice, not algebra.
- **MT19937 (Python `random`, PHP `mt_rand`):** 624 consecutive 32-bit outputs clone the state; invert the tempering
  with the standard `untemper` shifts (`>>11`, `<<7 & 0x9d2c5680`, `<<15 & 0xefc60000`, `>>18`) and feed the state
  back into a re-implementation. `randcrack` does it in one call.
- **Partial outputs:** Python `getrandbits(k)` for `k <= 32` leaks enough per call to solve the tempering as a linear
  system over GF(2); 32+ outputs of 8 bits is usually enough.
- **Time / PID / boot seeds:** brute-force a window around the challenge timestamp — `randcrack` and a loop over
  `int(time.time())` is a two-minute job. Docker/PHP seeds can include PID; iterate 1..65535.
- **`random.seed(x)` from user input:** reconstruct by calling the same library version locally, not by guessing.

## Nonce reuse and biased nonces

- **ECDSA/DSA nonce reuse:** two signatures sharing `r` give `k = (h1 - h2)/(s1 - s2) mod n` and then
  `d = (s1·k - h1)/r mod n`. With a *biased* (small) `k`, apply the hidden-number-problem lattice (`flatter`/`fpylll`).
- **Deterministic ECDSA (RFC 6979)** avoids reuse; a challenge that supplies `k` is handing you the key.
- **Derive/verify locally:** `der_ec.py verify` checks the equation with the recovered key, `der_ec.py build` emits a
  DER key for a solver script.

## RSA ladder (cheapest first)

1. **Small `e` with a small message:** integer `e`-th root of the ciphertext (`gmpy2.iroot`); no modulus needed.
2. **Common modulus, two exponents:** extended `gcd` on `e1, e2` recovers `m` without factoring.
3. **Shared prime across two moduli:** `gcd(n1, n2)` is `p`; use `RsaCtfTool --attack gcd` or two lines of Python.
4. **Fermat-close primes:** `p, q` within `2·n^(1/4)` — iterate `a = ceil(sqrt(n))`, check `a² - n` for a square.
   Use `math.isqrt`; float square roots silently fail past 2^53.
5. **Wiener:** `d < n^0.25 / 3`; continued fractions of `e/n` yield `d`.
6. **Håstad broadcast:** same message, same small `e`, different moduli -> CRT then integer root.
7. **Franklin-Reiter / related messages:** `m2 = a·m1 + b` with two ciphertexts -> polynomial `gcd` over `Z_n[x]`.
8. **Coppersmith:** known high bits of `p`, small roots of `f(x) = 0 mod n`, stereotyped messages — `SageMath`
   `small_roots`, or `flatter` for the lattice.
9. **Partial key / fault:** a faulty signature (`s` computed with a bad `p`) leaks `p` via `gcd(s^e - m, n)`.

## Symmetric and hash

- **CTR/OFB/ChaCha20 nonce reuse:** `C1 xor C2 = P1 xor P2`; a known plaintext decrypts the rest.
- **CBC bit-flipping:** modify `C[i-1]` to steer `P[i]`; the corruption lands in the previous block — use a
  sacrificial prefix.
- **Padding oracle:** flip the last byte of the previous block, watch `padding error` vs `invalid mac`, and decrypt
  byte-by-byte. `padbuster` or a 30-line script.
- **Length extension:** `SHA1/SHA256(secret||msg)` — recompute the state with `hashpump`/`hash_extender`.
- **CRC as integrity:** linear over GF(2); solve the correction with `reveng`, `pycrc`, or a small linear system.
- **LFSR:** 2·n output bits + Berlekamp-Massey recovers the taps; many CTF streams are an LFSR with a filter.

## Zero-knowledge and PQC recognition

- **Fiat-Shamir with a weak challenge:** if the verifier accepts a challenge the prover chooses, the proof is
  forgeable; check whether the challenge hashes the commitment or is supplied by the client.
- **Small subgroup / missing curve check:** a point outside the prime-order subgroup leaks the scalar bit-by-bit.
- **PQC recognition:** `ML-KEM` (Kyber) ciphertexts are ~768/1088/1568 bytes, `ML-DSA` (Dilithium) signatures
  2420/3293/4595 bytes; a challenge shipping those sizes plus `liboqs` is recognition, not cryptanalysis. Estimate
  parameters with the `lattice-estimator` before assuming an attack is feasible.

## Discipline

- Recover the primitive in a local script first, then point it at the live oracle.
- Print intermediates (recovered `k`, `d`, prime) so the writeup shows the step that fails when parameters change.

Sources: topic coverage informed by SeaOf0/dsh-redteam-model `modes/ctf-solver/refs/ctf-crypto` (MIT); distilled,
shortened and rewritten for this repository's 150-line reference budget.
