---
name: ctf-web
description: MUST load before the first curl or DOM inspection on a web challenge. Audits HTTP apps, browser DOM/HAR logs, proxies, content discovery, static source, caches, templates, and server-side flaws with curl, ffuf, katana, nuclei, Semgrep, Playwright, and mitmproxy.
license: MIT
compatibility: curl, jq, ffuf or feroxbuster, httpx, python3 >= 3.10; optional owasp-zap, caido, burpsuite, mitmproxy, gobuster, dirsearch, wfuzz, katana, hakrawler, gospider, waybackurls, gau, nuclei, arjun, x8, semgrep, ast-grep, whatweb, nikto, playwright, git-dumper, webcrack, testssl.sh.
metadata:
  category: web
  version: "1.8.4-dev.1"
  upstream: "ljagiello/ctf-skills, Cristallin2006/DSH-CTF-Mode, Ehekatl & CTF Tooling Atlas (MIT)"
---

# CTF Web Application Security Analysis

Perform disciplined browser/HTTP inspection, authorized endpoint mapping, proxy-differential review, and white-box source auditing. Route pure REST/GraphQL/gRPC/JWT/OAuth protocol audits to `ctf-api` and standalone token math to `ctf-crypto`.

## Step 1 — Browser, HTTP Header & Source Intake

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
curl -I -sS <target-url>
curl -sS <target-url>/robots.txt
whatweb <target-url> 2>/dev/null || true
```

- **White-box first:** Read routing tables, middleware, auth checks, template renderers, SQL/ORM layers, `Dockerfile`, and dependency manifests (`Semgrep`, `CodeQL`, `ast-grep`, `ripgrep`) before probing live routes.
- **Browser & HAR artifacts:** Inspect live DOM (`Elements`), saved `.har` network logs (`jq '.log.entries[].request.url' trace.har`), cookies/LocalStorage, CSP headers, and JS source maps (`source-map-explorer`, `webcrack`, `LinkFinder`/`SecretFinder`).

## Step 2 — Route by Web Competition Scenario

| Scenario | Core Local & Online Tools | Reference Guide |
| :--- | :--- | :--- |
| Proxies, authorized route/vhost/parameter discovery, crawling & URL pipelines | `Burp Suite`, `OWASP ZAP`, `Caido`, `mitmproxy`, `HTTP Toolkit`, `Charles`/`Fiddler`, `Postman`/`Insomnia`/`Bruno`, `ffuf`, `feroxbuster`, `gobuster`, `dirsearch`/`wfuzz`, `arjun`/`x8`/`paramspider`, `katana`/`hakrawler`/`gospider`, `waybackurls`/`gau`/`waymore`, `httpx`, `nuclei`, `gf`/`unfurl`/`qsreplace`/`anew`/`uro`, `git-dumper`, `nikto`, `wpscan` | [references/discovery-and-proxies.md](references/discovery-and-proxies.md) |
| HTTP headers, `ETag`/cache validators, cookies, CORS, TLS & proxy differentials | `curl`, `httpie`/`xh`, Browser DevTools, `HAR`, `testssl.sh`, `openssl s_client`, **CSP Evaluator**, **SSL Labs** | [references/http-and-auth-audit.md](references/http-and-auth-audit.md) |
| Source-to-sink code review (SQLi/ORM, SSTI, SSRF, XXE, deserialization, prototype pollution, DOM/XSS, frameworks) | `Semgrep`/`CodeQL`/`ast-grep`, `jq`, Python `urllib.parse`/`html`, `Playwright`/`Puppeteer`, `Next.js RSC` & `Elixir/BEAM` audits, **Webhook.site**, **Interactsh**, **RegEx101**, **PortSwigger Academy** / **HackTricks** / **SecLists** | [references/server-side-flaw-classes.md](references/server-side-flaw-classes.md) |

## Step 3 — Scope & Verification Discipline

- Reproduce findings cleanly with minimal `curl -v` or Python `httpx`/`urllib` scripts; never scan hosts outside the authorized CTF target.
- Document root causes alongside canonical defensive remediations (parameterization, contextual encoding, strict CSP, post-DNS SSRF allowlists).

## References

- [references/discovery-and-proxies.md](references/discovery-and-proxies.md) — `Burp`/`OWASP ZAP`/`Caido`/`mitmproxy`/`HTTP Toolkit`, `ffuf`/`feroxbuster`/`arjun`/`x8`, `katana`/`gau`/`LinkFinder`, `gf`/`unfurl`, and `HAR`/JS analysis.
- [references/http-and-auth-audit.md](references/http-and-auth-audit.md) — HTTP cache validators (`ETag`), cookies, CORS, JWT/OAuth checks, and reverse-proxy differentials.
- [references/server-side-flaw-classes.md](references/server-side-flaw-classes.md) — `Semgrep`/`CodeQL`/`ast-grep` static review, source-to-sink flaw classes, URL/HTML encoding, DOM/CSP, and modern web framework notes.
- [references/injection-and-server-side.md](references/injection-and-server-side.md) — SQLi unions/blind/time, SSTI engines, command and argument injection, SSRF pivots, LFI wrappers, XXE and deserialization.
- [references/auth-client-and-desync.md](references/auth-client-and-desync.md) — JWT/OAuth flaws, XSS and CSP bypass, prototype pollution, request smuggling, cache poisoning and race conditions.
