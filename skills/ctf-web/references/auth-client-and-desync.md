# Auth, Client-Side & HTTP Desync

Use when the bug needs a second identity, a browser context, or a disagreement between proxies about one request.

## JWT

- **alg confusion:** `alg: none` with an empty signature; RS256 -> HS256 where the public key is used as the HMAC
  secret (fetch `jwks.json`, convert PEM, sign).
- **`kid` injection:** path traversal (`../../dev/null`) or SQL in `kid` selects the verification key; a key you can
  predict makes the signature forgeable.
- **`jwk`/`jku` header:** point at your own key set when the library trusts the header.
- **Weak HMAC secret:** `hashcat -m 16500 jwt.txt wordlist` or `jwt_tool` dictionary mode; try the app name, version,
  and `secret`/`changeme` first.
- **Claim confusion:** `sub`, `role`, `admin`, `aud`, `iss` mismatches, case sensitivity, duplicate JSON keys, and
  type juggling (`"admin": true` vs `"1"`).

## OAuth2 / OIDC

- `redirect_uri` bypass: appended path, `@`, open redirect on an allowed host, `localhost` allowance.
- Missing or unvalidated `state` -> login CSRF; PKCE downgrade when `code_challenge` is optional.
- Token leakage through Referer, fragment routing, or a permissive CORS `Access-Control-Allow-Origin`.

## Sessions, cookies, CSRF

- Cookie attributes: `HttpOnly`, `Secure`, `SameSite`, `Domain` scope, and path scope.
- Fixation: a pre-set session id that survives login; cookie tossing from a subdomain that shares the parent domain.
- CSRF survives when `SameSite=None` without token checks; JSON endpoints are reachable with `text/plain` bodies.

## XSS and CSP

- Sinks: `innerHTML`, `document.write`, template interpolation with `v-html`/`dangerouslySetInnerHTML`, `eval`, `setTimeout(string)`,
  `location` assignment, and DOM clobbering via `id`/`name` collisions.
- Mutation XSS: payloads that are inert in the source but re-parse into markup after sanitisation (MathML/SVG,
  `<noscript>` re-parsing).
- CSP bypass: JSONP endpoints on an allowlisted host, `base-uri` missing -> `<base>` hijack, `script-src 'unsafe-inline'`,
  Angular/Google libraries as gadgets, and `strict-dynamic` with a DOM sink.
- Exfiltration under CSP: `img-src`, `connect-src`, DNS prefetch, and form-action to an allowed origin.

## Prototype pollution

- Client: `?__proto__[x]=y` reaching a `merge`/`extend`/`cloneDeep` call; confirm with `({}).x` in the console.
- Server (Node): `Object.prototype` pollution reaches `child_process` options (`shell`, `NODE_OPTIONS`) or template
  engines; look for `lodash.merge`, `qs` with `allowPrototypes`, and config parsers.

## Request smuggling and desync

- CL.TE / TE.CL: front-end uses `Content-Length`, back-end uses `Transfer-Encoding` (or vice versa); send a request
  whose body hides a second request and observe the poisoned response on the next connection.
- TE obfuscation: `Transfer-Encoding: chunked` with a space, casing, or a duplicate header.
- HTTP/2: `H2.CL` and `H2.TE` downgrades; header injection through `:path`.
- Impact: bypass front-end auth, poison the next user's response, or reach an internal admin route.

## Cache poisoning and deception

- Unkeyed inputs: `X-Forwarded-Host`, `X-Forwarded-Scheme`, `X-Original-URL`, `X-Rewrite-URL`, and any header the
  origin reflects into a cached page.
- Cache deception: request `/account/profile.css` so the CDN caches a personalised page under a static-looking key.
- Verify with a canary value and a second identity; a reflected header alone is not poisoning.

## Race conditions

- Single-packet attack: send the same request N times in one TCP segment (HTTP/2 multiplexing) to land them inside
  the same handler window.
- Targets: coupon redemption, balance transfer, vote counters, file-exists-then-write, and OTP verification.
- Prove impact with an invariant violation (balance below zero, limit exceeded), not with timing alone.

Sources: topic coverage informed by SeaOf0/dsh-redteam-model `modes/ctf-solver/refs/ctf-web` (MIT); distilled,
shortened and rewritten for this repository's 150-line reference budget.
