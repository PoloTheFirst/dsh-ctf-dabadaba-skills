# Offline Attack-Defence Patch Drills

Friction this closes: a patch that passes review in prose and fails on the tick. Live AD gives you
seconds and no second look, so the skill has to be a drill - read a diff, decide what the defender
must fix, and prove the fix on a local repro before touching a scored service.

Everything here is local. Fixtures bind `127.0.0.1` only; no event URLs, no opponent traffic.

## 1. What a Patch Must Satisfy

1. Closes the root cause, not the observed payload (a filter for one spelling leaves the other six).
2. Leaves the legitimate checker path byte-identical: same status, same body, same headers.
3. Adds no new surface: no debug endpoint, no wildcard CORS, no permissive proxy rule.
4. Rolls back in one command (`git revert <sha>` or `docker compose up -d --force-recreate svc`).

Before applying anything real:

```bash
git apply --check fix.patch && patch -p1 --dry-run < fix.patch   # both silent = applies cleanly
git checkout -b ad/patch-$(date +%s)                            # branch per patch, revert is one command
```

## 2. Read a Diff in 60 Seconds

```bash
python3 scripts/patch_check.py audit fix.patch
```

The audit prints, per touched file, hunk counts, guard markers found on added lines, sink markers
found on removed lines, and a verdict. Verdicts and what to do about them:

| Verdict | Meaning | Defender action |
| :--- | :--- | :--- |
| `deletion or move only` | nothing added enforces anything | reject, ask for the guard |
| `no guard marker in added lines` | cosmetic or WAF-style filter | demand the sink line be removed |
| `guard added but no known sink line removed` | second path to the same sink likely survives | re-read the file top to bottom |
| `guard added and sink line removed` | candidate root-cause fix | confirm with `replay` |

The marker lists are heuristics over added/removed lines, not a proof. A verdict of
`candidate root-cause fix` still has to survive §3-§5.

## 3. Drill A - Path Traversal in a File Read

Fixture (`drill/app.py`, original, ~10 lines):

```python
import http.server, pathlib
ROOT = pathlib.Path("/srv/app/data")
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        name = self.path.split("name=")[-1]
        body = (ROOT / name).read_bytes()          # vuln: no containment check
        self.send_response(200); self.end_headers(); self.wfile.write(body)
http.server.ThreadingHTTPServer(("127.0.0.1", 8010), H).serve_forever()
```

Patch to grade:

```diff
--- a/drill/app.py
+++ b/drill/app.py
@@ -4,5 +4,8 @@ class H(http.server.BaseHTTPRequestHandler):
-        name = self.path.split("name=")[-1]
-        body = (ROOT / name).read_bytes()
+        name = self.path.split("name=")[-1]
+        target = (ROOT / name).resolve()
+        if not target.is_relative_to(ROOT):
+            self.send_response(403); self.end_headers(); return
+        body = target.read_bytes()
```

Manifest (`drill/manifest.json`):

```json
{"probes": [
  {"id": "legit-read", "cmd": ["curl", "-s", "http://127.0.0.1:8010/read?name=note.txt"],
   "expect": {"regex": "hello"}},
  {"id": "traversal", "cmd": ["curl", "-s", "http://127.0.0.1:8010/read?name=../../../../etc/passwd"],
   "expect": {"regex": "root:", "invert": true}},
  {"id": "encoded", "cmd": ["curl", "-s", "http://127.0.0.1:8010/read?name=%2e%2e%2f%2e%2e%2fetc%2fpasswd"],
   "expect": {"regex": "root:", "invert": true}}
]}
```

```bash
python3 drill/app.py &                                # fixture listens on 127.0.0.1:8010
python3 scripts/patch_check.py replay drill/manifest.json   # unpatched: 1 of 3 probes passed
git apply fix.patch && python3 scripts/patch_check.py replay drill/manifest.json   # 3 of 3
```

Pass condition: unpatched fails the traversal probes, patched passes all three, and `legit-read` is
green in both runs. A patch that turns the legit probe red costs SLA every tick - that is a failed
patch even if the exploit is dead.

## 4. Drill B - Command Injection Through a Shell

```diff
-        out = subprocess.run("dig +short " + domain, shell=True, capture_output=True).stdout
+        out = subprocess.run(["dig", "+short", "--", domain], capture_output=True).stdout
```

Probe: `{"id": "inject", "cmd": ["curl", "-s", "http://127.0.0.1:8011/dns?domain=x;id"],
"expect": {"regex": "uid=", "invert": true}}`. The audit verdict is `guard added and sink line
removed` because `shell=True` disappears and `execv`-style argv form appears. Also probe `$(id)`,
`` `id` ``, newline, and a leading `-` flag smuggling case (`-c`), since `--` only stops option
parsing, not validation - a domain allowlist regex is the real guard.

## 5. Drill C - Audit-Only: Filter Versus Parameterisation

Two diffs fix the same SQLi. One adds `if "'" in q: return 400`; the other switches to
`cur.execute("SELECT flag FROM t WHERE name = ?", (q,))`. The first audits as a filter (the sink
line `execute("SELECT ... " + q)` survives); the second removes it. Grade yourself on spotting that
without running anything - that is the 60-second skill §2 measures.

## 6. Manifest Schema

`{"probes": [{"id": str, "cmd": [str, ...], "cwd": str?, "timeout": num?,
"expect": {"exit": int?, "stdout": str?, "regex": str?, "invert": bool?, "sha256": str?}}]}`.
`cmd` runs with `shell=False`; `invert: true` means the regex must NOT appear; `sha256` pins the
legit response body so a patch that changes bytes on the checker path is caught. Exit code is 0
only when every probe passes, so the manifest drops straight into a pre-deploy gate.

## 7. What Offline Cannot Teach

Tick pressure and the SLA clock, opponent traffic patterns, game-server checker quirks and their
exact request bytes, multi-service blast radius (patching A breaks B), team coordination under load,
and any judgement about whether a risky patch is worth the points. Offline you can drill the read-
decide-prove loop until it is automatic; the clock and the blast radius only exist live.
