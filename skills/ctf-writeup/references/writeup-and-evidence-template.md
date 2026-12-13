# CTF Writeup Skeleton, Evidence Capture & Disclosure Reference

## 1. Copy-Ready 10-Section Writeup Template

````markdown
# <Event Name> — <Challenge Title>

## 1. Challenge Metadata
- **Event:** <Event Name> (<YYYY-MM-DD>)
- **Category:** <Web / Crypto / Pwn / Rev / Forensics / ...>
- **Points / Solves:** <Points> (<Solves> solves)
- **Author:** <Author handle if listed>
- **Flag Format:** `CTF{...}`
- **Scope / Rules:** Authorized CTF challenge environment only.

## 2. Artifacts
| File | Size (bytes) | SHA-256 | Notes |
| :--- | ---: | :--- | :--- |
| `challenge.tar.gz` | `12345` | `<64-hex-sha256>` | Original provided bundle |

## 3. Environment
- **Container / OS:** e.g., `ubuntu:24.04` (`uname -m`)
- **Tool versions:** `python3 3.12.x`, `gdb 15.x`, `tshark 4.x` (recorded via `--version`)

## 4. Triage
- Summarize read-only findings (`file`, `strings`, `checksec`, `exiftool`, `capinfos`).
- Note closed dead ends briefly so readers see why alternative hypotheses were discarded.

## 5. Hypothesis
- Concise explanation of the core flaw, cryptographic assumption, or protocol mismatch.

## 6. Solve Path
1. **Step 1 — <Goal>:**
   ```bash
   <exact reproducible command>
   ```
   Observed output:
   ```text
   <concise confirming snippet>
   ```
2. **Step 2 — <Goal>:** ...

## 7. Flag
- **Recovered:** `CTF{<redacted-or-verified-flag>}`
- **Source:** Exact file offset, decrypted plaintext, or API response field.

## 8. Verification
- Re-ran the standalone solver in a clean working directory / container and confirmed identical output.
- Independent cross-check: e.g., verified plaintext re-encrypts to the original ciphertext, or parsed archive checksums match.

## 9. Defenses & Remediation
- **Root Cause:** <CWE / cryptographic or architectural flaw>
- **Concrete Fix:** <exact code patch, parameter validation, or configuration hardening>

## 10. References
- [<Primary Doc / RFC / Standard>](https://example.org) — retrieved YYYY-MM-DD
````

## 2. Deterministic Evidence Capture Commands

```bash
# Hash all original artifacts immutably before editing copies
sha256sum original/* > SHA256SUMS.txt

# Record terminal session reproducibly without manual copy-paste errors
script -q -f session.typescript        # or: asciinema rec session.cast

# Record exact runtime versions for reproducibility
{ uname -srm; python3 --version; gdb --version | head -n 1; } > tool_versions.txt
```

## 3. Pre-Publish Redaction & Safety Checklist

- [ ] Competition embargo lifted and event rules allow public writeups.
- [ ] Zero real credentials, API tokens, SSH/PGP private keys, or session cookies present.
- [ ] Zero personal workstation paths (`/home/<user>`, `/Users/<user>`) or internal private IPs leaked.
- [ ] Flag redacted if the challenge remains hosted on a permanent learning platform (e.g., HackTheBox active machines, pwn.college, OverTheWire).
- [ ] Third-party licenses and upstream tools properly credited; large corpora linked rather than copied.
- [ ] Any unintended organizer-platform or upstream CVE reported privately via coordinated disclosure before publication.
