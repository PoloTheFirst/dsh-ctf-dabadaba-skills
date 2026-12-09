---
name: ctf-api
description: Audits REST/OpenAPI, GraphQL, gRPC/Protobuf, WebSockets, JWT/JWKS, OAuth2/OIDC, and SAML APIs in authorized CTF labs using curl, jq, Postman/Bruno, kiterunner, schemathesis, grpcurl, protoc, inql, clairvoyance, graphw00f, websocat, jwt_tool, and mitmproxy.
license: MIT
compatibility: python3 >= 3.10, curl, jq, grpcurl, protoc, websocat or wscat; optional mitmproxy, caido, burpsuite, kiterunner, schemathesis, jwt_tool, inql, clairvoyance, graphw00f, httpie, xh, openssl.
metadata:
  category: api
  version: "1.5.0"
  upstream: "ljagiello/ctf-skills, Ehekatl CTF Tools & CTF Tooling Atlas (MIT)"
---

# CTF API, GraphQL, gRPC, WebSockets & Auth Protocols

Audit structured service contracts, schema reflection endpoints, binary RPC wire formats, real-time sockets, and stateless identity tokens cleanly in authorized CTF challenges.

## Step 1 — Protocol & Token Intake

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

1. Inspect OpenAPI/Swagger specs (`/openapi.json`, `/swagger.json`, `/docs`), GraphQL endpoints (`/graphql`), gRPC server reflection, or WebSocket upgrade headers (`101 Switching Protocols`).
2. Decode compact JWTs locally without sending tokens to third-party web tools:
   ```bash
   python3 scripts/jwt_inspect.py "<header.payload.signature>"
   ```

## Step 2 — Route by API Scenario

| Scenario Signal | Local & Online Tools | Reference Guide |
| :--- | :--- | :--- |
| REST/OpenAPI contracts, route discovery, property-based schema testing, BOLA/BFLA | `curl`, `httpie`/`xh`, `jq`, `Postman`/`Insomnia`/`Bruno`/`Hoppscotch`, `kiterunner`, `schemathesis`/`RESTler`, `Swagger UI`/`OpenAPI Generator`, `Caido`/`Burp`/`mitmproxy` | [references/rest-graphql-and-grpc.md](references/rest-graphql-and-grpc.md) |
| GraphQL introspection, disabled-introspection schema recovery, fingerprinting, batching | `curl`, `inql`, `clairvoyance`, `graphw00f`, `graphql-voyager`, Apollo Sandbox | [references/rest-graphql-and-grpc.md](references/rest-graphql-and-grpc.md) |
| gRPC & Protobuf reflection, schema-less binary framing | `grpcurl`, `evans`, `protoc --decode_raw`, `blackboxprotobuf` | [references/rest-graphql-and-grpc.md](references/rest-graphql-and-grpc.md) |
| WebSockets / SSE real-time channels & origin checks | `websocat`, `wscat`, `mitmproxy`, Browser DevTools WS tab | [references/rest-graphql-and-grpc.md](references/rest-graphql-and-grpc.md) |
| JWT/JWKS/JWE, OAuth2/OIDC/PKCE, SAML XML, Flask/Express cookies | `scripts/jwt_inspect.py`, `jwt_tool`, `flask-unsign`, `openssl`, `jwt.io`, `samltool.com` | [references/tokens-oauth-and-saml.md](references/tokens-oauth-and-saml.md) |

## Step 3 — Verification Rules

- Verify every access-control finding by comparing authenticated vs. unauthenticated or cross-user responses using explicit `curl -v` or Python `urllib`/`httpx` requests.
- Hand off browser DOM/CSP/XSS/template code reviews to `ctf-web` and cryptographic signing math to `ctf-crypto`.

## Step 4 — Offline Drills (practice, self-graded)

Friction closed: field guessing and "the token decoded, so it must be valid" - both are replaced by a schema census and an explicit verifier-policy test before any exploit attempt.

**Drill A - census a captured schema (no network needed after the capture):**

```bash
jq -r '.data.__schema.types[] | select(.fields) | .name as $t | .fields[] | $t + "." + .name + "(" + (.args | map(.name) | join(",")) + ")"' schema.json | sort > surface.txt
jq -r '.data.__schema.types[] | select(.inputFields) | .name as $t | .inputFields[] | $t + "." + .name' schema.json | sort >> surface.txt
grep -Ein '\.(role|isadmin|admin|owner|user|token|secret|import|burn)' surface.txt
```

Pass condition: every name in `surface.txt` is tagged object-id, mass-assignment or data-exposure before the first write request. Offline fixture: DVGA (MIT) - open introspection, `paste`/`pastes` object reads, `login` issuing `accessToken`/`refreshToken`, `importPaste` as the SSRF sink.

**Drill B - pin the verifier policy before forging anything:**

```bash
python3 scripts/jwt_inspect.py "$TOKEN"      # alg, kid/jku/jwk/x5u presence, exp hygiene
python3 scripts/jwt_inspect.py "$TOKEN" | sed -n '/AUDIT NOTES/,$p'
```

Pass condition: you can state in writing which algorithms the server accepts and where it loads the key from, and one negative control (untouched token replay) proves the route verifies at all. Then run the `alg: none`, HS/RS confusion, `jku` JWKS and `kid` recipes in [references/graphql-and-jwt.md](references/graphql-and-jwt.md) §7 against a local target only.

Not for: browser DOM/XSS/CSP review (`ctf-web`), signature math (`ctf-crypto`), or live multi-team play (`ctf-live`).
## References & Helpers

- [references/rest-graphql-and-grpc.md](references/rest-graphql-and-grpc.md) — OpenAPI (`kiterunner`/`schemathesis`), GraphQL (`inql`/`clairvoyance`/`graphw00f`), gRPC/Protobuf, WebSocket, and JSON Pointer recipes.
- [references/tokens-oauth-and-saml.md](references/tokens-oauth-and-saml.md) — JWT/JWKS, OAuth2/OIDC, SAML XML, and signed session cookie audit checklist.
- [references/graphql-and-jwt.md](references/graphql-and-jwt.md) — Introspection-first schema census, relay-node IDOR, mutation mass assignment and alias batching, closed-schema field recovery, gateway trust boundaries, and JWT verifier-policy tests (`alg: none`, HS/RS confusion, `jku` JWKS injection, `kid` traversal, weak HMAC).
- [scripts/jwt_inspect.py](scripts/jwt_inspect.py) — Zero-dependency Python 3 read-only JWT header/claims/hygiene inspector.
