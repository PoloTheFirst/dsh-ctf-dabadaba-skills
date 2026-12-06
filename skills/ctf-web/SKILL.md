---
name: ctf-web
description: Audits HTTP web applications, APIs, authentication/session flows, server-side templates, and input handling in authorized CTF challenges using modern tools (curl, httpx, ffuf, jq). Use when an HTTP service or web source bundle is the primary target.
license: MIT
compatibility: curl, jq, ffuf or feroxbuster, httpx, python3 >= 3.10; optional mitmproxy.
metadata:
  category: web
  version: "1.0.0"
  upstream: "ljagiello/ctf-skills & Cristallin2006/DSH-CTF-Mode (MIT, rewritten)"
---

# CTF Web Application Security Analysis

Conduct disciplined HTTP surface mapping, authentication/authorization review, and server-side code auditing in authorized CTF environments. Route pure token cryptography to `ctf-crypto` and binary services to `ctf-reverse`/`ctf-pwn`.

## Step 1 — Surface Mapping & Source Inspection

1. **When source code is provided (white-box):** Read routing tables, middleware, auth decorators, template renderers, database queries, and `Dockerfile`/`package.json`/`requirements.txt` first.
2. **When testing an authorized live lab URL (black-box):** Inspect headers, cookies, TLS, robots/OpenAPI specs, and client bundles before running active discovery:
   ```bash
   curl -i -sS <target-url>
   curl -sS <target-url>/robots.txt
   ```
3. **Modern route discovery (authorized lab scope only):** Prefer `ffuf` or `feroxbuster` over legacy `dirb`/`dirbuster`:
   ```bash
   ffuf -u <target-url>/FUZZ -w <wordlist> -mc 200,301,302,401,403 -t 20
   ```

## Step 2 — Audit Core Web Vulnerability Classes

- **Authentication, Sessions & Access Control** → Load [references/http-and-auth-audit.md](references/http-and-auth-audit.md)
  - Review JWT header/algorithm verification, cookie flags (`HttpOnly`, `SameSite`, `Secure`), OAuth/OIDC `redirect_uri` & `state` checks, IDOR/BOLA object ownership checks, and reverse-proxy path/header normalization differences.
- **Server-Side Input, Dataflow & Parser Flaws** → Load [references/server-side-flaw-classes.md](references/server-side-flaw-classes.md)
  - Trace untrusted input from HTTP parameters, headers, and file uploads to SQL queries, template engines, outbound HTTP clients (SSRF), XML/YAML/deserialization parsers, and prototype/object-merge paths.

## Step 3 — Verification & Defensive Hygiene

- Confirm exact request/response differentials cleanly with `curl -v` or Python `urllib`/`requests` so findings are 100% reproducible.
- Document root cause (e.g., missing parameterization, unvalidated allowlist, parser differential) alongside the minimal defensive fix.
- Never target third-party hosts outside the explicit CTF challenge scope.

## References

- [references/http-and-auth-audit.md](references/http-and-auth-audit.md) — HTTP headers, JWT/OAuth/session audit checks, and proxy differentials.
- [references/server-side-flaw-classes.md](references/server-side-flaw-classes.md) — Input validation, query/template/parser safety review checklist.
