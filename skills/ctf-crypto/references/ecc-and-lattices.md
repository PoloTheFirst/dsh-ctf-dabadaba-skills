# ECC, Lattices (`flatter`, `fpylll`, SageMath) & ZKP Analysis

## Elliptic Curve Parameter Audit

1. Verify `discriminant != 0 (mod p)`: singular curves (`4a^3 + 27b^2 == 0 mod p`) map ECDLP into additive or multiplicative `F_p`.
2. Compute curve order `N = E.order()` in SageMath or `py_ecc`:
   - **Anomalous (`N == p`):** Smart's p-adic lift solves ECDLP in linear time.
   - **Smooth order:** Pohlig-Hellman solves DLP modulo each small prime-power factor and recombines via CRT.
   - **Small embedding degree `k` (`N | p^k - 1`):** MOV Weil/Tate pairing reduction maps ECDLP into `F_{p^k}^*`.
   - **Invalid-curve / quadratic twist:** Verify whether server validates `(x, y)` lies on `E(F_p)` and checks prime subgroup membership.

## ECDSA / Schnorr Nonce Diagnostics & Lattices

- **Repeated nonce `k` (identical `r`):** Immediately yields `k = (z1 - z2) * (s1 - s2)^-1 mod n` and private key `d`.
- **Single-sample small nonce:** `k = (randbits(b) + c) mod n` with small `b` needs no lattice: exhaust `2^b` candidates, keep each that reproduces `r = (k*B).x mod n`, then `d = (s*k - z) * r^-1 mod n` and forge. Try this before building any basis.
- **Biased / truncated nonces (HNP), Knapsack, LWE, Coppersmith:**
  - Use **`flatter`** (fast iterated lattice compression) or **`fpylll`** (BKZ-20/30) when SageMath's default LLL stalls in dimensions `40–100+`.
  - Scale basis columns evenly so the hidden short vector coordinates share balanced Euclidean norms.
  - Use **`galois`** (Python) or SageMath `GF(p^k)` for fast finite-field arithmetic and polynomial factorization.

## EdDSA / Ed25519 Verification and Torsion Keys

- Verification solves `S*B = R + k*A` with `k = H(R || A || M)`; a library may instead check the cofactor-8 form `8*S*B = 8*R + 8*k*A` - identical on the prime-order subgroup, so both forms accept honest signatures.
- Small-order `A` (order 4 or 8) with `x != 0` passes an identity-only guard (`A != identity`): `k*A` collapses to `(k mod ord(A))*A`, so set `R = S*B - (k mod ord(A))*A` and a chosen `S` verifies for a signature the victim never issued.
- Triage: multiply the key by 8 - a point that survives `8*A` is torsion; re-derive `k` with the sign bit of `A` cleared before trusting the forgery.

## Zero-Knowledge Proofs (ZKP) & Post-Quantum CTFs

- **Circom / SnarkJS / Halo2 / Noir:** Audit `.circom` / `.nr` circuits for **under-constrained signals** (`<--` assignment without matching `===` quadratic constraint), missing range checks (`Num2Bits` overflow modulo prime `r`), and Fiat-Shamir transcript omissions (missing public inputs or commitments in hash challenge).
- **Post-Quantum (LWE / NTRU / Kyber / Dilithium):** Check small noise variance, reused error polynomials, non-centered reduction bugs, or missing rejection sampling checks.

## Extended Lattices, Post-Quantum, ZKP & Secret Sharing (Atlas)

- **Lattice libraries:** `NTL` (C++ `LLL_XD` / `BKZ_XD`), `fpylll`, and `flatter` (fast high-dimension reduction for knapsack, HNP, and LWE challenges).
- **Post-quantum experimentation:** `liboqs` / `pqcrypto` for inspecting Kyber/ML-KEM, Dilithium/ML-DSA, and NTRU parameter sets; **Magma** / SageMath for supersingular isogeny graphs (CSIDH/SIDH educational instances).
- **ZKP ecosystems & audit focus:** Beyond `circom`/`snarkjs`, recognize `gnark` (Go), `arkworks`/`bellman`/`halo2` (Rust), `noir`, and `zokrates`—audit for underconstrained witness signals (`<--` without `===`), missing range checks, Fiat-Shamir transcript omissions, and proof malleability.
- **Secret sharing & MPC:** `ssss` / `gfshare` (Shamir over GF(p)/GF(2^8), Lagrange interpolation verification) and `MP-SPDZ` for multi-party computation CTF simulations.
