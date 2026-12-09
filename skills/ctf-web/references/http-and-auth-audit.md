# HTTP, Authentication & Proxy Differential Audit

## Token & Session Review

1. **JWT verification checklist:**
   - Does the server enforce a pinned allowlist of signature algorithms (`RS256` vs. `HS256` confusion, `alg: none` rejection)?
   - Are `kid`, `jku`, and `x5u` headers strictly constrained or ignored?
   - Are `exp`, `aud`, `iss`, and revocation state validated server-side?
2. **Cookies & CSRF/CORS:**
   - Inspect `Set-Cookie` attributes (`Secure`, `HttpOnly`, `SameSite`, `Domain`, `Path`).
   - Verify `Access-Control-Allow-Origin` does not reflect arbitrary origins alongside `Access-Control-Allow-Credentials: true`.
3. **OAuth / OIDC & Access Control:**
   - Check exact-match `redirect_uri` validation, single-use `state`/`PKCE`, and server-side ownership checks on every resource ID (BOLA/IDOR).

## Reverse-Proxy & Allowlist Differentials

- Compare how front-end proxies (Nginx, Caddy, Envoy) vs. back-end frameworks (Flask, Express, Spring, Phoenix/BEAM) normalize:
  - URL path dot segments (`..`, `%2f`, `;param`), trailing slashes, and case sensitivity.
  - Trust boundaries on `X-Forwarded-For`, `X-Forwarded-Host`, and `Host` headers.
  - Content-Length vs. Transfer-Encoding framing consistency.
- **Self-SSRF request splitting:** a server-side client that forwards an attacker-named header and POSTs to `127.0.0.1:<proxy>` hands you the framing - `urllib3` adds its own `Content-Length` only when the caller supplied none, so a short supplied length cuts the body at a chosen offset (`&stuff=`) and the proxy parses the remainder as a pipelined `POST /give_flag` carrying `X-Real-IP: 127.0.0.1`, a trust header only a container-local origin can satisfy. Check every endpoint that `urlopen`s an internal host with a parameter string built unencoded.
- **Filtered read path vs. unfiltered render path:** escaping on one route does not protect another that prints the same field (`|safe`, `Markup`, `dangerouslySetInnerHTML`); enumerate every render path before assuming the filter holds.
