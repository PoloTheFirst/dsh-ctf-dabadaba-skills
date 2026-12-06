# Live CTF: Attack-Defense, KotH & Defensive Operations Reference

## 1. Rules of Engagement & Scope Boundaries

- Confirm permitted actions in writing from the competition rules before deploying filters, WAFs, or automation:
  - Are service-level reverse proxies/WAFs permitted, or only application-level patches?
  - Are outbound connections restricted or rate-limited?
  - What is the flag submission endpoint rate limit and duplicate-flag penalty?
- Never target the game server (`CTFd`, `rCTF`, `kCTF`, `FAUST`, `ENOWARS`, `saarCTF`, `ctf-gameserver`, `pwnboard`), VPN gateways, or non-competition subnets.
- Require explicit human approval before restarting production services, altering firewall rules, or executing bulk automation across hosts.

## 2. First-Tick Baseline & Backup Checklist

```bash
# 1. Record service inventory and versions
mkdir -p baseline && cd baseline
ss -lntup > ports.txt
ps auxf > procs.txt
docker compose ps > containers.txt 2>/dev/null || true

# 2. Initialize local git tracking on editable service directories
git -C /srv/services init && git -C /srv/services add -A && git -C /srv/services commit -m "tick-0 baseline"

# 3. Rotate traffic captures safely (e.g., 5-minute PCAP rings, cap total disk)
tcpdump -i any -s 0 -G 300 -W 24 -w /var/tmp/pcap/ring_%Y%m%d_%H%M%S.pcap 'not port 22'
```

*Adjust interface, snaplen, disk quota, and retention (`-W`) so captures never exhaust vulnbox disk space and degrade SLA.*

## 3. Monitoring & Defensive Telemetry Stack

- **Metrics & logs:** `Prometheus` + `Grafana` + `Loki` (or `ELK`) tracking per-service HTTP 5xx rate, TCP reset rate, response latency, disk usage, and container restart count.
- **Network detection:** `Zeek` for structured protocol logs (`http.log`, `conn.log`, `dns.log`) and `Suricata` for lightweight signature alerts on anomalous traffic against your own vulnbox.
- **Host integrity:** `auditd` rules on flag directories and service binaries, `osquery` periodic queries for unexpected listeners/cron/systemd units, `Velociraptor` or `Wazuh` for multi-host fleet visibility, and `Fail2ban` (only if event rules allow IP throttling without blocking game checkers!).
  - **Warning:** Never block the official game checker IP! Always allowlist checker CIDRs first.

## 4. Safe Surgical Patching & Rollback Workflow

1. **Reproduce checker flow:** Extract a clean game-checker request sequence from your tick-0 PCAP so you can replay functional checks after every edit.
2. **Isolate root cause:** Correlate suspicious requests from `Zeek`/`tshark` with service logs and source code (`ctf-web`, `ctf-reverse`, `ctf-pwn`).
3. **Apply minimal patch in a branch/copy:** Prefer fixing the actual bug (parameterized SQL, bounds check, path canonicalization, cryptographic verification, secret rotation) over brittle regex filtering.
4. **Verify SLA locally:** Re-run your checker replay against the patched container/binary and verify identical status codes, headers, and timings.
5. **Deploy with instant rollback:** Keep the previous container image tag or binary backup ready (`git revert` / `docker compose up -d`) so any unexpected checker failure is reversed within seconds.

## 5. Team Coordination Board Schema

Keep one authoritative markdown/shared status table updated on every change:

| Service | Port | Owner | SLA Status | Patch Version | Open Hypotheses | Last Updated (UTC) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `service-a` | `8080` | `@alice` | `UP (100%)` | `v2 (auth fix)` | Reviewing WebSocket handler | `14:20Z` |

## 6. King-of-the-Hill (KotH) Discipline

- Read the exact king-file/flag ownership rules and allowed defensive measures first.
- Prioritize clean service uptime, fast detection of unauthorized changes (`auditd`, checksums), and credential/SSH key hygiene where permitted.
- Avoid destructive actions (fork bombs, disk exhaustion, corrupting shared binaries) that violate sportsmanship or break scoring checkers.
- Keep timestamped logs of all configuration changes and defensive findings for the post-event debrief (`ctf-writeup`).
