---
name: ctf-api
description: Audits REST/OpenAPI, GraphQL, gRPC/Protobuf, WebSockets, JWT/JWKS, OAuth2/OIDC, and SAML APIs in authorized CTF labs using curl, jq, Postman/Bruno, kiterunner, schemathesis, grpcurl, protoc, inql, clairvoyance, graphw00f, websocat, jwt_tool, and mitmproxy.
license: MIT
compatibility: python3 >= 3.10, curl, jq, grpcurl, protoc, websocat or wscat; optional mitmproxy, caido, burpsuite, kiterunner, schemathesis, jwt_tool, inql, clairvoyance, graphw00f, httpie, xh, openssl.
metadata:
  category: api
  version: "1.4.0"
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

## References & Helpers

- [references/rest-graphql-and-grpc.md](references/rest-graphql-and-grpc.md) — OpenAPI (`kiterunner`/`schemathesis`), GraphQL (`inql`/`clairvoyance`/`graphw00f`), gRPC/Protobuf, WebSocket, and JSON Pointer recipes.
- [references/tokens-oauth-and-saml.md](references/tokens-oauth-and-saml.md) — JWT/JWKS, OAuth2/OIDC, SAML XML, and signed session cookie audit checklist.
- [scripts/jwt_inspect.py](scripts/jwt_inspect.py) — Zero-dependency Python 3 read-only JWT header/claims/hygiene inspector.
