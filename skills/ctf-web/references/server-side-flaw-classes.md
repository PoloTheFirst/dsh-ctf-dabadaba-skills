# Server-Side Flaw Classes & Code Review Checklist

## High-Signal Source-to-Sink Checks

| Sink Type | Vulnerable Pattern | Safe Remediation |
| :--- | :--- | :--- |
| **Database queries** | String concatenation / format strings in SQL or NoSQL query objects | Parameterized queries / strict schema validation |
| **Template engines** | Passing user-controlled strings as template source instead of context data | Static template files with auto-escaping enabled |
| **Template options (EJS 3.1.6)** | Request data merged into render options: a JSON cookie makes `req.cookies.jwt` an object, `mainJwt.split` throws, the catch block forwards it to `res.render`, and `settings['view options'].outputFunctionName` compiles as JS (CVE-2022-29078) | Upgrade ejs; pass only whitelisted primitives as locals; never spread request data into `settings` |
| **Outbound HTTP (SSRF)** | Fetching user-supplied URLs without DNS/IP validation after redirect resolution | Allowlist domains/schemes; block loopback, link-local, and RFC1918 IPs post-resolution |
| **File handling / uploads** | Joining untrusted filenames directly to filesystem paths or executing uploaded files | Canonicalize (`realpath`) within base dir; store uploads with random IDs outside webroot |
| **OS command injection** | Denylist rejecting only `/` and `..` before `os.popen`/`system`; `.` survives, names the cwd (`os.access('.', ...)` passes) and the shell rebuilds the parent path from relative tokens | Pass an argv list to `subprocess.run`/`execFile`; never hand a string to a shell |
| **Infrastructure REPL (stdin)** | Raw stdin piped into an IaC/config interpreter (`terraform console`, `redis-cli`, `psql`, `jq`, `python -i`, node repl), so its builtin `file()`/`exec()`/`:load` is code execution rather than a query | Never expose an interpreter to untrusted stdin; wrap it in a fixed command allowlist |
| **Parsers & serialization** | Deserializing untrusted binary/YAML/XML streams with external entities or gadget classes | Use strict JSON/safe loaders (`yaml.safe_load`, disable DTD/external entities) |
| **Object merging (JS)** | Recursive merge copying `__proto__`, `constructor`, or `prototype` keys | Use `Object.create(null)` or explicitly reject prototype keys |
| **Auth lookup (login)** | Username used to index an object, so `__proto__` returns `Object.prototype` and a truthy membership check authenticates; the same concatenated lookup admits the `' OR 1=1--` tautology | Own-property check (`Object.hasOwn`) or a `Map`, plus parameterized queries |
| **DOM / Browser output** | Unescaped insertion into `innerHTML`, `dangerouslySetInnerHTML`, or `javascript:` URLs | Contextual output encoding + strict Content-Security-Policy (CSP) |

- Denylist bypass shape: `/` and `..` are the wrong characters to ban - `.`, `${IFS}`, globs and newline-split tokens all survive, and the shell expands them against the cwd the process started in. Echo-test the expansion (`printf '%s\n' <token>`) before the popen call, then pivot to an argv allowlist.
- REPL payout: `file("./challenge.py")` reads the service's own source, so a sentinel filter on the flag string is bypassed at the input - read the sink instead of the payoff, and wrap it in `base64encode()` when the guard also eats your output.
- The throw is the invitation: an object where a string is expected cannot `.split`, so a catch block that recovers by forwarding the same request data into `res.render` hands the gadget its entry point - audit every catch path for request data reaching render options.

## Template Execution Is Not the Payout

- A template injection proof that renders arithmetic only proves evaluation; a deployment can rename or inject the flag variable after render.
- Trap: treating template execution as the finish line instead of locating where the flag is bound.
- Fallback: read the deployment manifest for the flag name, then enumerate template context keys; if the value arrives only at deploy time and is absent from the image, report `insufficient_handout`.
- Deploy-time constants: `process.env.FLAG || "<test default>"`, `os.getenv("FLAG", "…")`, and a compose service with no `env_file` mean the graded value arrives at deploy time - record the needed artifact instead of burning calls.
- Verify: key enumeration prints the sink name and the value hashes to the manifest digest.
