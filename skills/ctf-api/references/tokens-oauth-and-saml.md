# JWT, OAuth2/OIDC, SAML & Session Token Auditing

## JWT & JWK Verification Checklist

1. Decode locally first with `python3 scripts/jwt_inspect.py <token>` (or `jwt.io` only for synthetic CTF tokens).
2. Audit server-side verification logic:
   - **Algorithm pinning:** Does verification reject `alg: none` and enforce an explicit asymmetric allowlist (`RS256`/`ES256`/`EdDSA`) so public PEM keys cannot be accepted as `HS256` HMAC secrets?
   - **Header parameters:** Are `kid`, `jku`, `x5u`, `jwk`, and `x5c` strictly ignored or restricted to pinned internal key IDs?
   - **Claims:** Are `exp`, `nbf`, `iss`, `aud`, and `sub` verified on every protected route?
   - **Signing key strength:** Check for hardcoded/weak HMAC secrets in challenge source or `jwt_tool` / `hashcat -m 16500` in authorized labs.

## Framework Signed Cookies

- **Flask (`itsdangerous`):** Base64url JSON payload + timestamp + HMAC; inspect payload locally without the secret using `flask-unsign --decode --cookie "<cookie>"`.
- **Express (`cookie-session`) / Django / Rails:** Inspect cookie encoding format (`base64`, `zlib`, signed JSON) and verify `HttpOnly`, `Secure`, `SameSite`, and key rotation.

## OAuth2 / OIDC & SAML XML

- **OAuth2 / OIDC:** Audit exact-match `redirect_uri` validation (subdomains, path traversal, open redirects), `state` CSRF binding, PKCE `code_verifier`/`code_challenge` enforcement, and `id_token` `nonce`/`aud` checks.
- **SAML 2.0:** Decode Base64/Deflate assertions (`samltool.com` or Python `zlib.decompress(..., -15)`), inspect XML signature wrapping boundaries (`<ds:Signature>` scope vs. application XPath query), and verify `NotBefore`/`NotOnOrAfter`/`AudienceRestriction`.
