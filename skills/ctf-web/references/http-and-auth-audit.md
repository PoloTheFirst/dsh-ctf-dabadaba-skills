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
