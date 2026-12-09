---
name: ctf-live
description: Coordinates authorized Attack-Defense and King-of-the-Hill live CTF operations with SLA-first availability, minimal service patching, telemetry (Prometheus, Grafana, Loki), host/network defense (Suricata, Zeek, Wazuh, Fail2ban, osquery, Velociraptor), and CTFd/rCTF/FAUST/ENOWARS game-server workflows. Use during live multi-team CTF events.
license: MIT
compatibility: POSIX shell with git, docker, tmux, tcpdump/tshark, curl, jq; optional ansible, prometheus, grafana, suricata, zeek, osquery, fail2ban, parallel.
metadata:
  category: live
  version: "1.5.1"
  upstream: "CTF Tooling Atlas (MIT, authored clean-room)"
---

# Live CTF: Attack-Defense & King-of-the-Hill Operations

In live multi-team CTFs, **service uptime and SLA preservation outweigh one-off exploits**. Operate strictly within event rules: never target event infrastructure, scoreboards, or out-of-scope networks, and gate destructive actions behind human review.

## Step 1 — Read Scoring Rules & Baseline Your Services (First 15 Minutes)

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

1. Read the official SLA formula, tick duration, flag lifetime, submission rate limits, and patching constraints (e.g., whether binary/container rebuilds or reverse proxies are permitted).
2. Snapshot clean initial service configs, binaries, and container images into a local `git` repo before modifying anything.
3. Map every exposed port, process, credential, and health-check endpoint on your assigned vulnbox/KotH host.

```bash
ss -lntup && docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}'
```

## Step 2 — Defensive Telemetry & Rapid Patching Loop

| Layer | Recommended Stack | Purpose |
| :--- | :--- | :--- |
| **Game platform awareness** | `CTFd`, `rCTF`, `kCTF`, `FAUST`, `ENOWARS`, `saarCTF`, `ctf-gameserver`, `pwnboard` | Track ticks, SLA checker status, and score trends |
| **Traffic capture & IDS** | `tcpdump`/`tshark` (rotating PCAPs), `Zeek`, `Suricata` | Detect opponent probes, replay checker behavior, spot new exploits |
| **Host visibility & alerting** | `auditd`, `osquery`, `Wazuh`, `Velociraptor`, `Fail2ban` | Spot unauthorized persistence, file changes, or rogue processes |
| **Observability** | `Prometheus`, `Grafana`, `Loki`, `ELK` | Monitor SLA latency, error rates, CPU/RAM spikes per tick |
| **Reproducible deployment** | `Docker`, `Ansible`, `git`, `tmux` | Roll out minimal patches with instant rollback capability |

## Step 3 — Operational Discipline

- **SLA before everything:** Test every patch against a local reproduction of the game checker before deploying; a broken health check costs SLA points every tick.
- **Minimal surgical patches:** Fix the exact root cause (input validation, auth check, bounds check, dependency config) without breaking legitimate checker functionality or expected wire responses.
- **KotH stability:** In King-of-the-Hill, harden authorized persistence/monitoring strictly within competition rules and prioritize clean availability over aggressive disruption.
- **Team coordination:** Maintain a shared live board (`service | owner | SLA status | known vuln | patch deployed | last updated`) to prevent duplicate effort and colliding restarts.
- **Capture evidence for post-game:** Archive rotating PCAPs, patch diffs (`git diff`), and incident timestamps cleanly for `ctf-writeup`.

## Step 4 — Offline Patch Drills (practice, self-graded)

Friction this closes: a patch that reads fine in review and still leaks on the tick, because nobody
proved it before deploy. Drill the read-decide-prove loop offline, on local fixtures only.

```bash
python3 scripts/patch_check.py audit fix.patch          # verdict per touched file in ~60s
python3 scripts/patch_check.py replay drill/manifest.json   # local repro probes, exit 0 = all pass
git apply --check fix.patch                             # applies cleanly before you touch anything
```

Three drills (path traversal, command injection, filter-versus-parameterisation) with fixtures,
patches and manifests in [references/ad-patch-drills.md](references/ad-patch-drills.md). Pass
condition each time: the exploit probe fails unpatched, passes patched, and the legitimate checker
probe stays green in both runs.

Not solvable offline: tick pressure, opponent traffic, checker request bytes, and multi-service
blast radius. Drills train the loop, not the clock.

## Scripts

- [scripts/patch_check.py](scripts/patch_check.py) — `audit` grades a unified diff per touched file (guards added, sinks removed, verdict); `replay` runs a JSON probe manifest against a local fixture and exits 0 only when every probe passes.

## References

- [references/ad-koth-and-defense.md](references/ad-koth-and-defense.md) — Attack-Defense tick cadence checklist, rotating PCAP capture, safe patching & rollback workflow, KotH hardening principles, and rules-of-engagement boundaries.
