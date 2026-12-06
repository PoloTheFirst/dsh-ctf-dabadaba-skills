# ECC, Diffie-Hellman & Lattice Reductions

## Elliptic Curve Parameter Audit

1. Verify `discriminant != 0 (mod p)`: singular curves (`4a^3 + 27b^2 == 0 mod p`) map DLP to additive or multiplicative group of `F_p`.
2. Compute curve order `N = E.order()` in SageMath:
   - **Anomalous (`N == p`):** Smart's p-adic lift solves ECDLP in linear time.
   - **Smooth order:** Pohlig-Hellman solves DLP modulo each small prime power factor and combines via CRT.
   - **Small embedding degree `k` (`p^k - 1` divisible by `N`):** MOV reduction maps ECDLP into `F_{p^k}^*`.
3. **Invalid-curve / twist checks:** Confirm whether the implementation validates that input `(x, y)` lies on `y^2 = x^3 + ax + b (mod p)` and belongs to the prime-order subgroup.

## Signature Nonce Diagnostics (ECDSA / Schnorr)

- **Identical `r` across two signatures:** Same nonce `k` immediately yields `k = (z1 - z2) * (s1 - s2)^-1 mod n` and private key `d`.
- **Biased / truncated nonces (MSB/LSB known):** Formulate as Hidden Number Problem (HNP) and solve via CVP/SVP using LLL or BKZ-20 in SageMath.

## Lattice Setup Rules

- Always scale basis columns so target short vector entries have balanced Euclidean norms.
- Prefer LLL for dimensions `<= 40` and BKZ (`block_size=20..30`) for dimensions `40..80`.
- Verify every candidate short vector against the original modular congruence equations.
