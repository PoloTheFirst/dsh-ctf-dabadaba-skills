# Hashes, KDFs, OpenSSL Certificates & Classical Ciphers

## Hash Identification, Digests & Key Derivation

```bash
# OpenSSL digests & X.509 / RSA key inspection
openssl dgst -sha256 sample.bin
openssl x509 -in cert.pem -noout -text
openssl rsa -pubin -in pub.pem -text -noout

# Hash format identification & authorized CTF cracking
name-that-hash -t "<hash>"          # or haiti <hash>
hashcat -m 0 hashes.txt rockyou.txt # MD5; -m 100 SHA1; -m 1400 SHA256; -m 16500 JWT; -m 22000 WPA
john --wordlist=rockyou.txt hashes.txt
```

- **SHA-2 vs. SHA-3:** Equal 256-bit digest lengths (`64` hex chars) differ completely; confirm via Python `hashlib.sha256` vs. `hashlib.sha3_256`.
- **HMAC & Length Extension:** Verify keyed MACs with Python `hmac.new(key, msg, hashlib.sha256)`. Raw Merkle-Damgård constructions `H(secret || msg)` (MD5, SHA-1, SHA-256, SHA-512—NOT SHA-3/BLAKE2/HMAC) allow length extension via `hlextend` or `hashpump`.
- **PBKDF2 & HKDF:** Reproduce keys exactly with `hashlib.pbkdf2_hmac(alg, password, salt, iterations, dklen)` or RFC 5869 `HKDF(ikm, salt, info, length)` (`cryptography.hazmat.primitives.kdf.hkdf`).

## Classical Ciphers, XOR & Online Workbenches

- **Multi-byte repeating XOR:** Run `xortool -c 20 cipher.bin` (space most frequent) or `xortool -l <keylen>` using Hamming-distance key-length estimation and frequency analysis.
- **Classical ciphers (Caesar, ROT13, Vigenère, Affine, Hill, Rail Fence, Playfair, Substitution, Enigma):** Use **CyberChef**, **CrypTool Online**, **dCode (`dcode.fr`)**, **Boxentriq**, or **quipqiup** (fast cryptogram/substitution solver).
- **Archive & ZIP Crypto:** Legacy ZipCrypto (weak stream cipher) with `>= 12` known plaintext bytes (e.g., PNG header, shared boilerplate file) is broken cleanly without brute force using **`bkcrack`**:
  ```bash
  bkcrack -C encrypted.zip -c target.png -P known.zip -p header.png
  bkcrack -C encrypted.zip -c target.png -k <k0> <k1> <k2> -d decrypted.png
  ```

## Additional Protocol, PKI, Collision & Classical Tooling (Atlas)

- **TLS / SSH / PGP / PKI inspection:** `sslyze`, `testssl.sh`, `tlsfuzzer` (TLS protocol/cipher analysis); `ssh-keygen -y`, `ssh-audit`, `paramiko` (SSH key/server checks); `pgpdump`, `gpg --list-packets`, `age`, `step`, `cfssl`, `keytool` (PGP/PKI/Java keystore inspection).
- **Container hash extraction (`*2john`):** `zip2john`, `rar2john`, `7z2john`, `office2john`, `pdf2john`, `keepass2john` feed directly into `john` or `hashcat` (authorized CTF archives only).
- **MD5/SHA-1 collision research:** `fastcoll`, `md5collgen`, `hashclash` (understand chosen-prefix vs. identical-prefix collision constraints when a challenge checks `md5(a) == md5(b)` with `a != b`).
- **Classical & word-segmentation helpers:** `py-enigma` / `CrypTool` (Enigma), `Tunny` (Lorenz), `wordninja` / `wordfreq` / **Nutrimatic** / **OneLook** (segmenting spaces-removed plaintext and solving regex-constrained word puzzles).
