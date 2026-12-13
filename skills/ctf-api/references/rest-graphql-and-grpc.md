# REST, GraphQL, gRPC/Protobuf & WebSockets Reference

## REST & JSON Diagnostics (`curl`, `xh`, `jq`)

```bash
# Inspect JSON response and follow JSON Pointer paths (RFC 6901)
curl -sS https://[REDACTED-HOST]/api/v1/items | jq '.items[0]'

# Compare ETag / If-None-Match conditional requests (RFC 9110)
curl -i -sS -H 'If-None-Match: "etag-value"' https://[REDACTED-HOST]/api/v1/profile

# Inspect CORS preflight response cleanly
curl -i -X OPTIONS -H "Origin: https://untrusted.example" \
  -H "Access-Control-Request-Method: PUT" https://[REDACTED-HOST]/api/v1/profile
```

## GraphQL Auditing

```bash
# Check if introspection is enabled
curl -sS -X POST https://[REDACTED-HOST]/graphql \
  -H 'Content-Type: application/json' \
  -d '{"query":"{ __schema { types { name fields { name } } } }"}' | jq '.data.__schema.types[].name'
```

- Use `inql` or `graphql-voyager` to visualize types, mutations, and deprecated/hidden fields.
- Audit authorization per resolver (nested objects often skip top-level middleware), alias/batch rate-limit accounting, and depth/complexity bounds.

## gRPC & Protobuf Wire Inspection

```bash
# List reflected services and methods
grpcurl -plaintext target.local:50051 list
grpcurl -plaintext target.local:50051 describe package.ServiceName

# Decode raw protobuf payloads without a .proto schema
protoc --decode_raw < payload.bin
```

- Use `evans` for interactive gRPC exploration and `blackboxprotobuf` (Python) for decoding undocumented binary fields.

## WebSockets & Server-Sent Events (SSE)

```bash
websocat -v ws://[REDACTED-HOST]:8080/ws
curl -N -H "Accept: text/event-stream" https://[REDACTED-HOST]/events
```

- Check WebSocket handshake `Origin` validation, per-message authorization (not just initial upgrade auth), and message schema validation.

## Extended API Route, OpenAPI & GraphQL Tooling (Atlas)

- **API route discovery & schema testing:** `kiterunner` (OpenAPI-informed route discovery on authorized lab targets), `schemathesis` and `RESTler` (property-based & stateful OpenAPI/Swagger schema testing), `Swagger UI`, `OpenAPI Generator`, and `Postman` / `Bruno` collections.
- **GraphQL fingerprinting & schema recovery:** `graphw00f` (identify GraphQL engine implementations) and `clairvoyance` (reconstruct schema fields from field-suggestion errors when introspection is disabled in authorized CTF apps).
