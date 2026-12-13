# Web Discovery, Proxies, HAR & Client Bundle Analysis

## Authorized Lab Discovery & Crawling

```bash
# Fast directory, file, and virtual-host discovery (prefer ffuf/feroxbuster over legacy dirb)
ffuf -u http://[REDACTED-HOST]/FUZZ -w wordlist.txt -mc 200,204,301,302,401,403 -t 25
ffuf -u http://[REDACTED-HOST] -H "Host: FUZZ.target.local" -w subdomains.txt -fs <default-size>
feroxbuster -u http://[REDACTED-HOST] -w wordlist.txt --depth 2 --no-state

# Endpoint crawling, tech fingerprinting & parameter discovery
katana -u http://[REDACTED-HOST] -d 2 -jc
httpx -u http://[REDACTED-HOST] -title -tech-detect -status-code -content-length
arjun -u http://[REDACTED-HOST]/api/search
```

- **CMS & Template Scanners (authorized lab only):** `nuclei` (specific template tags), `nikto`, `wpscan` (WordPress CTFs), and `git-dumper` (exposed `/.git/HEAD`).

## Intercepting Proxies & Browser Artifacts

- **Proxies:** **Burp Suite**, **Caido** (lightweight Rust web proxy), and **mitmproxy** (`mitmweb` / `mitmdump` Python scripting) for inspecting request/response framing, HTTP/2 headers, and WebSockets.
- **HAR files (`.har`):** Parse saved browser captures cleanly with `jq`:
  ```bash
  jq -r '.log.entries[] | "\(.response.status) \(.request.method) \(.request.url)"' capture.har
  ```
- **Client-side JS & Encoding:**
  - Unpack Webpack/Vite source maps (`*.js.map`) with `source-map-explorer` or `webcrack` / `js-beautify`.
  - Decode URL percent-encoding (`urllib.parse.unquote` / `unquote_plus`) and HTML entities (`html.unescape`) cleanly in Python 3.
  - Use **Playwright** or **Chromium `--headless`** to reproduce client-side DOM/CSP/XSS behaviors deterministically.
- **Authorized OOB & Online Helpers:** `webhook.site`, `app.interactsh.com`, `csp-evaluator.withgoogle.com`, `regex101.com`, and `testssl.sh`.

## Extended Proxies, Crawlers, URL Pipelines & Static Source Review (Atlas)

- **Proxies & HTTP clients:** `OWASP ZAP`, `HTTP Toolkit`, `Charles` / `Fiddler`, `Postman` / `Insomnia` / `Bruno` / `Hoppscotch` alongside `Burp`, `Caido`, and `mitmproxy`.
- **Content, archive & JS surface mapping (authorized targets only):** `dirsearch`, `wfuzz`, `x8` (fast Rust hidden-parameter discovery), `paramspider`, `hakrawler`, `gospider`, `waybackurls`, `gau`, `waymore`, `LinkFinder`, and `SecretFinder`.
- **URL normalization & pattern triage:** `gf` (with `gf-patterns`), `unfurl`, `qsreplace`, `anew`, and `uro` for deduplicating and filtering large endpoint inventories.
- **Static white-box auditing:** `Semgrep`, `CodeQL`, and `ast-grep` to query AST-level sink patterns cleanly across multi-file Node/Python/Go/Java/PHP challenge repositories.
- **Curated reference corpora (link upstream, never vendor):** **SecLists**, **FuzzDB**, **Assetnote Wordlists**, **PortSwigger Web Security Academy**, and **HackTricks**.
