---
name: ctf-crypto
description: Analyzes cryptographic algorithms, mathematical structures, parameter weaknesses, and constraint-solving paths in CTF challenges including RSA, block/stream ciphers, ECC, lattices, PRNGs, and ZKPs. Use when ciphertexts, keys, or crypto source code are provided.
license: MIT
compatibility: python3 >= 3.10 with pycryptodome, sympy, gmpy2, z3-solver; optional sagemath and RsaCtfTool.
metadata:
  category: crypto
  version: "1.0.0"
  upstream: "ljagiello/ctf-skills & Cristallin2006/DSH-CTF-Mode (MIT, rewritten)"
---

# CTF Cryptography Analysis

Analyze mathematical primitives, key generation flaws, and oracle contracts in authorized CTF crypto challenges. If the algorithm lives inside a compiled binary, start with `ctf-reverse` first.

## Step 1 — Fast Triage

Run the bundled read-only analyzer on hex, base64, or numeric challenge artifacts:

```bash
python3 scripts/crypto_triage.py <artifact-file>
```

Identify:
- **Primitive family:** RSA / factoring, symmetric block/stream, ECC / Diffie-Hellman, lattice / LWE, PRNG / LCG / MT19937, hash / MAC, or ZKP / post-quantum.
- **Oracle contract:** Exact inputs accepted, outputs returned (ciphertext, timing, error classes, parity bits), and query limit.
- **Modulus & parameter sizes:** Bit length of `n`, exponent `e`, curve order, block size (8 or 16 bytes), and nonce reuse.

## Step 2 — Diagnostic Decision Tree

1. **RSA & Number Theory** → Load [references/rsa-and-number-theory.md](references/rsa-and-number-theory.md)
   - Check `gcd(n_i, n_j)` across multiple moduli, small `e` (`m^e < n` or Hastad broadcast), close primes (Fermat), smooth `p - 1` (Pollard `p-1`), Wiener/Boneh-Durfee small `d`, and partial key/message exposure (Coppersmith).
2. **Symmetric, Stream & PRNG** → Load [references/symmetric-and-prng.md](references/symmetric-and-prng.md)
   - Check ECB repeated 16-byte blocks, CBC IV reuse or padding error differentials, CTR/GCM/ChaCha20 nonce reuse (XOR cancels keystream; GHASH polynomial leak), linear/affine CRC models, LCG modulus recovery, and MT19937 624-word state observation.
3. **ECC, Diffie-Hellman & Lattices** → Load [references/ecc-and-lattices.md](references/ecc-and-lattices.md)
   - Verify curve order factorization (Pohlig-Hellman), anomalous curves (`#E(F_p) == p`, Smart's lift), singular curves, invalid-curve points, ECDSA nonce reuse/bias (HNP via LLL/BKZ), and knapsack/LWE lattice reductions.

## Step 3 — Implementation Hygiene (Python 3 Only)

- Always use `pycryptodome` (`from Crypto.Util.number import long_to_bytes, bytes_to_long, inverse`), never legacy `pycrypto` or Python 2 `print`/division.
- Use `gmpy2.iroot(c, e)` for exact integer roots—floating-point `c ** (1/e)` loses precision above 53 bits.
- Use `sympy` or `sagemath` for finite fields, polynomial roots (`small_roots`), and LLL/BKZ lattice basis reduction.
- Verify recovered plaintexts deterministically by re-encrypting against the challenge's exact parameters before concluding.

## References & Helpers

- [references/rsa-and-number-theory.md](references/rsa-and-number-theory.md) — RSA parameter diagnostics and factoring checklist.
- [references/symmetric-and-prng.md](references/symmetric-and-prng.md) — Block/stream modes, CRC linearity, and PRNG state analysis.
- [references/ecc-and-lattices.md](references/ecc-and-lattices.md) — ECC curve checks, ECDSA nonce bias, and lattice reduction setup.
- [scripts/crypto_triage.py](scripts/crypto_triage.py) — Zero-dependency Python 3 ciphertext and integer diagnostic helper.
