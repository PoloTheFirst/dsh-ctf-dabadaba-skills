# Passive DNS, Web Archives & Geolocation Reference

## DNS & Certificate Transparency

```bash
for rr in A AAAA TXT MX NS CNAME SOA CAA; do
  echo "=== $rr ==="
  dig +short "$rr" example.org
done
whois example.org | grep -iE 'registrar|creation|name server|status'
curl -sS "https://crt.sh/?q=%25.example.org&output=json" | jq -r '.[].name_value' | sort -u
```

## Archival Lookup (Wayback CDX API)

```bash
curl -sS "https://web.archive.org/cdx/search/cdx?url=example.org/*&output=json&fl=timestamp,original,statuscode&collapse=urlkey&limit=50"
```

## Visual Geolocation Triangulation

1. **Macro region:** Driving side, license-plate aspect ratio, language/script, bollards, electrical grid/pole style, vegetation.
2. **Micro anchor:** Street names, shop phone prefixes, transit route numbers, mountain/skyline silhouette, rooftop patterns.
3. **Verification:** Match at least three fixed spatial features (road angle, intersection geometry, facade windows) against satellite imagery before finalizing coordinates.

## Extended Passive Infrastructure, Account & Blockchain OSINT (Atlas)

- **Passive internet intelligence:** **FOFA**, **ZoomEye**, **Netlas**, **BinaryEdge**, **GreyNoise**, **SecurityTrails**, **AlienVault OTX**, **Robtex**, **urlscan.io**, **VirusTotal**, and **DNSdumpster** (correlate ASN, TLS certs, banners, and historical DNS).
- **Username & email verification (challenge accounts only):** `Blackbird`, `social-analyzer`, `Holehe`, `Epieos`, `GHunt`, `PhoneInfoga` — curated indexes at **OSINT Framework**, **Bellingcat Toolkit**, and **IntelTechniques**; preserve evidence with `Hunchly` or timestamped local exports.
- **Blockchain OSINT:** **Etherscan**/**BscScan**/**Polygonscan**/**Solscan**/**Blockchair**/**mempool.space** for public tx/contract history; **Arkham**, **Breadcrumbs**, **MetaSleuth** for public graph tracing; **revoke.cash** for approval inspection.
