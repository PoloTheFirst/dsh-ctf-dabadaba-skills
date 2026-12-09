# RSA & Number Theory Diagnostics

## Parameter Checklist

| Condition | Mathematical Mechanism | Verification Tooling |
| :--- | :--- | :--- |
| `e = 3` and `m^3 < n` | Exact integer cube root (`gmpy2.iroot`) | `gmpy2`, Python 3 |
| Same `m`, small `e`, `k >= e` moduli | Chinese Remainder Theorem (Hastad) | `sympy.ntheory.modular.crt` |
| Shared prime across `n1, n2` | `math.gcd(n1, n2) > 1` | Python stdlib `math` |
| `|p - q|` small | Fermat factorization around `isqrt(n)` | `gmpy2.isqrt` |
| `p - 1` or `p + 1` smooth | Pollard `p-1` / Williams `p+1` | `sympy.factorint`, `ecm` |
| `e.bit_length() == n.bit_length()` (`e` about as large as `n`) | Route to Wiener first: continued fraction convergents of `e/n` recover small `d`; try the lattice only if that fails | `sympy` / Python `fractions` |
| Small private `d < n^0.25 / 3` | Continued fraction convergents of `e/n` (Wiener) | `sympy` / `sagemath` |
| Known MSB/LSB bits of `p` or `m` | Coppersmith univariate small roots | `sagemath` `.small_roots()` |
| Same `n`, coprime `e1, e2`, same `m` | Extended GCD Bezout coefficients (`u*e1 + v*e2 = 1`) | `pow(c1, u, n) * pow(c2, v, n) % n` |

- **Decoy branches:** an `*_fake.py` module or a modulus planted in a helper branch is a decoy payout - it never satisfies the handout gate, even when it decrypts to a plausible flag; route to the branch the win path actually uses.

## Oracle Contract Verification

- **Parity / LSB oracle:** Requires exact binary-search bounds using rational arithmetic (`fractions.Fraction`) to avoid integer rounding drift.
- **PKCS#1 v1.5 padding oracle:** Confirm exact error distinction between bad padding, invalid UTF-8, and decryption failure before modeling intervals.
- **External factoring lookup:** Check `factordb` or local `yafu`/`cado-nfs` only for moduli under ~300 bits where small factors or known primes are expected.

## Extended Number Theory & Factoring Tooling (Atlas)

- **Algebra systems:** `PARI/GP` (`gp -q`, fast `factor()`, `znlog()`, `qflll()`), **Magma** (online calculator for high-degree number fields, modular curves, and elliptic-curve/isogeny arithmetic), `rsatool` (reconstruct PEM keys from `p, q, e`).
- **Factorization scaling:** `ecm` (GMP-ECM for medium prime factors ~20–60 digits) bridges trial division/Pollard rho and full GNFS (`cado-nfs` / `yafu` / `msieve`).
- **Additional RSA checks:** ROCA fingerprint detection (weak Infineon key generation), Franklin-Reiter related-message attack, partial key exposure via Coppersmith, and parity/Bleichenbacher oracle diagnostics.
