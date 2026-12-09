---
name: ctf-osint
description: Guides passive CTF OSINT verification across handles, domains, archives, geolocation, media provenance, ISBN/bibliographic lookups, and public blockchain explorers using Wayback, RDAP, crt.sh, Shodan/Censys/FOFA, Sherlock/Maigret/Blackbird, ExifTool, OSM/Overpass, QGIS, SunCalc, Sentinel Hub, and Whisper.
license: MIT
compatibility: curl, dig, whois, exiftool, jq, python3 >= 3.10; optional sherlock, maigret, blackbird, holehe, theHarvester, yt-dlp, ffmpeg, whisper, tesseract, isbnlib, python-stdnum, qgis.
metadata:
  category: osint
  version: "1.5.0"
  upstream: "ljagiello/ctf-skills, Ehekatl CTF Tools & CTF Tooling Atlas (MIT)"
---

# CTF Passive OSINT Investigation

Perform strictly passive intelligence correlation against public records, challenge-planted accounts, and challenge media. Correlate at least two independent sources before asserting an identity or location, and never dox private individuals or probe non-challenge systems.

## Step 1 — Extract Seeds & Preserve Evidence

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
sha256sum <artifact> && exiftool -a -G1 -s <image-or-document>
```

Catalog every exact clue before pivoting: handles, emails, domains, EXIF camera/GPS tags, timestamps/timezones, watermarks, signage/language, ISBN/barcodes, and public code commits. Record source URLs, UTC timestamps, and negative results (`Hunchly`/`Obsidian`).

## Step 2 — Route by OSINT Scenario

| Scenario | Offline CLI & Online Web Tools | Reference Guide |
| :--- | :--- | :--- |
| Domains, DNS, RDAP/WHOIS, CT logs, BGP/ASN, passive service/threat intel | `dig`/`drill`, `whois`, **ICANN RDAP**, **`crt.sh`**, **Shodan**, **Censys**, **FOFA**, **ZoomEye**, **Netlas**, **BinaryEdge**, **GreyNoise**, **SecurityTrails**, **AlienVault OTX**, **Robtex**, **ViewDNS**, **bgp.he.net**, `theHarvester` | [references/dns-archives-and-geo.md](references/dns-archives-and-geo.md) |
| Archives, search dorking, usernames/emails, public Git & blockchain explorers | Search operators, **Wayback Machine** (CDX), `archive.today`, `Sherlock`, `Maigret`, `Blackbird`, `social-analyzer`, **WhatsMyName**, `Holehe`/`Epieos`/`GHunt`, `PhoneInfoga`, `OSINT Framework`, **Arkham**/**Breadcrumbs**/**MetaSleuth**/**revoke.cash** | [references/dns-archives-and-geo.md](references/dns-archives-and-geo.md) |
| Geolocation, satellite/street imagery, shadows, video/audio & bibliographic/media ID | **Google Lens**, **Yandex**, **TinEye**, **OSM**, **Overpass Turbo**, **Mapillary**, **KartaView**, **Wikimapia**, **QGIS**, **GeoJSON**, **SunCalc**, **PeakVisor**, **Sentinel Hub**/**EO Browser**/**NASA Worldview**, **InVID**/**WeVerify**/**Bellingcat**, `yt-dlp`, `ffmpeg`, `Whisper`, **Shazam**/**MusicBrainz**/**Discogs**/**IMDb**/**OpenLibrary**/**ISBNdb**/**WorldCat**/**Crossref** | [references/geolocation-and-media.md](references/geolocation-and-media.md) |

## Step 3 — Verification & Ethics Guardrails

- Always verify GeoJSON `[longitude, latitude]` vs. map `(latitude, longitude)` ordering and confirm exact flag rounding/casing rules.
- Cross-confirm locations against at least three fixed spatial anchors on satellite/map layers before concluding.
- Respect privacy, platform terms, and legal boundaries; CTF authorization applies only to challenge-planted artifacts.

## References

- [references/dns-archives-and-geo.md](references/dns-archives-and-geo.md) — Passive DNS, RDAP, CT logs, Shodan/Censys/FOFA/OTX, Wayback CDX, username/email/Git pivoting, and blockchain OSINT.
- [references/geolocation-and-media.md](references/geolocation-and-media.md) — Reverse image search, OSM/Overpass/Mapillary/Sentinel Hub, QGIS/GeoJSON, SunCalc shadow math, `Whisper`/video/audio ID, and ISBN/bibliographic verification.
