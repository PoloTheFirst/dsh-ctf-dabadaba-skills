---
name: ctf-osint
description: Guides passive open-source intelligence verification for CTF challenges including DNS/WHOIS records, Certificate Transparency logs, web archives, image metadata, and visual geolocation. Use when public artifacts or identifiers must be correlated passively.
license: MIT
compatibility: curl, dig, whois, exiftool, jq, python3 >= 3.10.
metadata:
  category: osint
  version: "1.1.0"
  upstream: "ljagiello/ctf-skills (MIT, rewritten)"
---

# CTF Passive OSINT Investigation

Conduct strictly passive verification against public records, challenge-created accounts, and challenge media. Never dox private individuals or interact intrusively with non-challenge systems.

## Step 1 — Extract Seeds from Handout Artifacts

1. Pull exact strings, handles, email addresses, domains, GPS coordinates, timestamps, and camera metadata from challenge files:
   ```bash
   exiftool -a -u -g1 <image-or-doc>
   ```
2. Separate **author-planted challenge entities** (fictional usernames, challenge domains, competition dates) from incidental real-world noise.

## Step 2 — Run Passive Verification Tracks

Load [references/dns-archives-and-geo.md](references/dns-archives-and-geo.md) for command reference:

1. **Infrastructure & DNS:** Inspect `A`/`AAAA`/`TXT`/`MX`/`NS`/`SOA`/`CAA` records (`dig +noall +answer ANY <domain>` or explicit record queries), `whois`, and public Certificate Transparency logs (`crt.sh`).
2. **Historical Web & Code:** Query Wayback Machine snapshots (`web.archive.org/cdx/search/cdx`) and public Git commit metadata/tags on challenge repositories.
3. **Visual Geolocation:** Analyze signage language, road markings, utility poles, transit liveries, sun/shadow azimuth + timestamp (`SunCalc`), and architectural landmarks—cross-confirming on at least two independent references (satellite + street-level map).
4. **Identifier Pivot Discipline:** Normalize usernames, avatars (perceptual/SHA-256 hashes), and bio clues; record every link in your evidence ledger before pivoting further.

## Step 3 — Scope & Confirmation Rules

- Cross-verify coordinates, dates, and flag strings against the challenge prompt's exact formatting rules (rounding precision, timezone, casing).
- Stop immediately if a lead resolves to a real private individual unrelated to the CTF organizer's stated infrastructure.

## References

- [references/dns-archives-and-geo.md](references/dns-archives-and-geo.md) — Passive DNS, CT log, Wayback CDX, and visual geolocation verification checklist.
