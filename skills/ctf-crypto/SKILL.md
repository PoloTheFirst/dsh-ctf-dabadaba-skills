---
name: ctf-crypto
description: MUST load before bash on any ciphertext, key, hash, PRNG, or signature; bundles scripts/der_ec.py (DER/ECDSA build, parse, verify). Covers RSA/factoring, classical and stream ciphers, ECC, lattices, PQC, ZKP, and secret sharing with SageMath, fpylll, RsaCtfTool, and pycryptodome.
license: MIT
compatibility: python3 >= 3.10 (pycryptodome, sympy, gmpy2, z3-solver, fpylll, ecdsa, py_ecc), openssl, sagemath; optional pari/gp, flatter, RsaCtfTool, rsatool, cado-nfs, yafu, ecm, hashcat, john, xortool, bkcrack, reveng, randcrack, liboqs, circom, snarkjs, sslyze, ssh-audit.
metadata:
  category: crypto
  version: "1.8.4-dev.1"
  upstream: "ljagiello/ctf-skills, Cristallin2006/DSH-CTF-Mode, Ehekatl & CTF Tooling Atlas (MIT)"
---

# CTF Cryptography Analysis

Diagnose mathematical primitives, parameter weaknesses, oracle contracts, and cipher modes systematically. If the algorithm is compiled inside an executable, recover its exact logic with `ctf-reverse` first.

**Start here.** The `skill` result prints `Base directory for this skill: <path>`; invoke the helper there in ONE bash call: `python3 "<base>/scripts/der_ec.py" {build,parse,order,verify}` - e.g. `build --p 17 --a 0 --b 1 --gx 6 --gy 8 --n 18 --d 5 --out key.der`. Write your own DER/ECDSA code only when no subcommand matches.

## Step 1 — Fast Byte, Digest & Format Triage

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
python3 scripts/crypto_triage.py <artifact-file>
openssl dgst -sha256 <file>
openssl x509 -in cert.pem -noout -subject -issuer -dates -modulus 2>/dev/null || true
```

Identify immediately:
- **Encoding vs. Encryption:** Hex, Base32/64/64url/85/91, XOR/bitmasks (`CyberChef`, `xortool`, `Ciphey`, `BaseCrack`, `ctf-misc/scripts/decode_chain.py`).
- **Primitive family & oracle contract:** Inputs accepted, error/timing/parity responses, query limits, block size (`8`/`16` B), modulus bit-length, and nonce reuse.

## Step 2 — Route by Cryptographic Scenario

| Scenario | Core Local & Online Tools | Reference Guide |
| :--- | :--- | :--- |
| Hashes (`MD5`/`SHA-1`/`SHA-2`/`SHA-3`), collisions, `HMAC`/`PBKDF2`/`HKDF`, length extension, TLS/SSH/PGP/PKI, `*2john`, classical/Enigma | `openssl`, `hashcat`, `john` (`*2john`), `haiti`, `hashpump`, `fastcoll`/`md5collgen`, `xortool`, `py-enigma`/`Tunny`, `sslyze`/`tlsfuzzer`, `ssh-audit`, `pgpdump`/`step`/`keytool`, `CyberChef`, `dCode`, `quipqiup`, `Nutrimatic` | [references/hashes-kdf-and-classical.md](references/hashes-kdf-and-classical.md) |
| RSA, factoring, small `e`/Hastad/Wiener/Coppersmith, CRT/ROCA/parity, discrete log | `RsaCtfTool`, `rsatool`, `gmpy2`, `sympy`, `SageMath`, `PARI/GP`, `Magma`, `cado-nfs`, `yafu`, `msieve`, `ecm`, `FactorDB`, `Alpertron` | [references/rsa-and-number-theory.md](references/rsa-and-number-theory.md) |
| Group-action Diffie-Hellman over permutation (`S_n`) or matrix groups: public base `g`, `A = g^a`, `B = g^b` | `SageMath`, `sympy.combinatorics`, pure `python3`: per-cycle rotation offsets give `a mod L` and `b mod L`, so `g^(ab)` is rebuilt without a discrete-log search | [references/symmetric-and-prng.md](references/symmetric-and-prng.md) |
| AES (ECB/CBC/CTR/GCM), ChaCha20, RC4, ZipCrypto KPA, CRC linearity, LCG/MT19937/LFSR, SAT/SMT | `pycryptodome`, `bkcrack`, `reveng`/`pycrc`, `randcrack`, `Dieharder`/`PractRand`, `z3`/`PySAT`/`CaDiCaL`/`MiniZinc`, `SageMath` | [references/symmetric-and-prng.md](references/symmetric-and-prng.md) |
| Elliptic Curves, ECDSA HNP, LWE/knapsack lattices, Post-Quantum, ZKP circuits, Shamir/MPC | `SageMath`, `flatter`, `fpylll`, `NTL`, `py_ecc`, `ecdsa`, `liboqs`/`pqcrypto`, `circom`/`snarkjs`/`gnark`/`arkworks`/`halo2`/`noir`, `ssss`/`gfshare`, `MP-SPDZ` | [references/ecc-and-lattices.md](references/ecc-and-lattices.md) |

## Step 3 — Precision & Verification Hygiene (Python 3 Only)

- Always use `pycryptodome` (`from Crypto.Util.number import long_to_bytes, bytes_to_long, inverse`) and exact integer roots (`gmpy2.iroot`); never float `c ** (1/e)` or Python 2 syntax.
- For high-dimension lattices (`dim >= 50`), prefer `flatter`, `fpylll` BKZ, or `NTL` over naive LLL.
- Deterministically verify every recovered key or plaintext by re-encrypting against the exact challenge parameters.

## Checkpoint discipline
- Run `scripts/der_ec.py` before hand-writing DER parsing or scalar recovery: `build`, `parse`, `order` and `verify` cover ECDSA/ECDH key handling, each with `--help`.
- Persist the recovered scalar, modulus or plaintext to `out/` together with the exact command that produced it; once a key verifies, spend the remaining budget forging or signing rather than re-deriving it.

## References & Helpers

- [references/hashes-kdf-and-classical.md](references/hashes-kdf-and-classical.md) — OpenSSL, TLS/SSH/PGP/PKI, hashes/collisions/length extension, `*2john`/`hashcat`, `xortool`, and classical/Enigma toolkits.
- [references/rsa-and-number-theory.md](references/rsa-and-number-theory.md) — RSA attacks, `RsaCtfTool`/`rsatool`, `PARI/GP`/`Magma`/`ecm`/`cado-nfs`/`yafu`/`FactorDB`, and oracle verification.
- [references/symmetric-and-prng.md](references/symmetric-and-prng.md) — AES/ChaCha20/RC4, `bkcrack` ZipCrypto KPA, `reveng`/`pycrc` CRC over GF(2), `Dieharder`/`PractRand`, PRNG recovery, and SAT/SMT.
- [references/ecc-and-lattices.md](references/ecc-and-lattices.md) — ECC curves, ECDSA HNP, `flatter`/`fpylll`/`NTL` lattices, PQC (`liboqs`), ZKP (`circom`/`gnark`/`halo2`/`noir`), and Shamir/MPC.
- [references/prng-and-nonce-attacks.md](references/prng-and-nonce-attacks.md) — LCG/MT19937 recovery, nonce reuse, the RSA attack ladder from small-e to Coppersmith, CBC oracles, LFSR and PQC recognition.
- [scripts/crypto_triage.py](scripts/crypto_triage.py) — Zero-dependency Python 3 entropy, ECB duplicate, encoding, and integer factor triage helper.
- [scripts/der_ec.py](scripts/der_ec.py) — Zero-dependency Python 3 SEC1/ASN.1 DER builder/parser, supersingular curve-order check, and ECDSA verify helper: `python3 scripts/der_ec.py verify --p 17 --a 0 --b 1 --gx 6 --gy 8 --n 18 --d 5 --r 10 --s 5 --z 3`.
