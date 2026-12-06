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
