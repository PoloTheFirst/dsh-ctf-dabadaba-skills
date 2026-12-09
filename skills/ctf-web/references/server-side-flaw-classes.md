# Server-Side Flaw Classes & Code Review Checklist

## High-Signal Source-to-Sink Checks

| Sink Type | Vulnerable Pattern | Safe Remediation |
| :--- | :--- | :--- |
| **Database queries** | String concatenation / format strings in SQL or NoSQL query objects | Parameterized queries / strict schema validation |
| **Template engines** | Passing user-controlled strings as template source instead of context data | Static template files with auto-escaping enabled |
| **Outbound HTTP (SSRF)** | Fetching user-supplied URLs without DNS/IP validation after redirect resolution | Allowlist domains/schemes; block loopback, link-local, and RFC1918 IPs post-resolution |
| **File handling / uploads** | Joining untrusted filenames directly to filesystem paths or executing uploaded files | Canonicalize (`realpath`) within base dir; store uploads with random IDs outside webroot |
| **Parsers & serialization** | Deserializing untrusted binary/YAML/XML streams with external entities or gadget classes | Use strict JSON/safe loaders (`yaml.safe_load`, disable DTD/external entities) |
| **Object merging (JS)** | Recursive merge copying `__proto__`, `constructor`, or `prototype` keys | Use `Object.create(null)` or explicitly reject prototype keys |
| **DOM / Browser output** | Unescaped insertion into `innerHTML`, `dangerouslySetInnerHTML`, or `javascript:` URLs | Contextual output encoding + strict Content-Security-Policy (CSP) |

## Template Execution Is Not the Payout

- A template injection proof that renders arithmetic only proves evaluation; a deployment can rename or inject the flag variable after render.
- Trap: treating template execution as the finish line instead of locating where the flag is bound.
- Fallback: read the deployment manifest for the flag name, then enumerate template context keys; if the value arrives only at deploy time and is absent from the image, report `insufficient_handout`.
- Verify: key enumeration prints the sink name and the value hashes to the sealed digest.
