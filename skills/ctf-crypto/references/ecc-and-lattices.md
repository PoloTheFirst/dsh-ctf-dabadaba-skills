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
- **Biased / truncated nonces (HNP), Knapsack, LWE, Coppersmith:**
  - Use **`flatter`** (fast iterated lattice compression) or **`fpylll`** (BKZ-20/30) when SageMath's default LLL stalls in dimensions `40–100+`.
  - Scale basis columns evenly so the hidden short vector coordinates share balanced Euclidean norms.
  - Use **`galois`** (Python) or SageMath `GF(p^k)` for fast finite-field arithmetic and polynomial factorization.

## Zero-Knowledge Proofs (ZKP) & Post-Quantum CTFs

- **Circom / SnarkJS / Halo2 / Noir:** Audit `.circom` / `.nr` circuits for **under-constrained signals** (`<--` assignment without matching `===` quadratic constraint), missing range checks (`Num2Bits` overflow modulo prime `r`), and Fiat-Shamir transcript omissions (missing public inputs or commitments in hash challenge).
- **Post-Quantum (LWE / NTRU / Kyber / Dilithium):** Check small noise variance, reused error polynomials, non-centered reduction bugs, or missing rejection sampling checks.

## Extended Lattices, Post-Quantum, ZKP & Secret Sharing (Atlas)

- **Lattice libraries:** `NTL` (C++ `LLL_XD` / `BKZ_XD`), `fpylll`, and `flatter` (fast high-dimension reduction for knapsack, HNP, and LWE challenges).
- **Post-quantum experimentation:** `liboqs` / `pqcrypto` for inspecting Kyber/ML-KEM, Dilithium/ML-DSA, and NTRU parameter sets; **Magma** / SageMath for supersingular isogeny graphs (CSIDH/SIDH educational instances).
- **ZKP ecosystems & audit focus:** Beyond `circom`/`snarkjs`, recognize `gnark` (Go), `arkworks`/`bellman`/`halo2` (Rust), `noir`, and `zokrates`—audit for underconstrained witness signals (`<--` without `===`), missing range checks, Fiat-Shamir transcript omissions, and proof malleability.
- **Secret sharing & MPC:** `ssss` / `gfshare` (Shamir over GF(p)/GF(2^8), Lagrange interpolation verification) and `MP-SPDZ` for multi-party computation CTF simulations.
