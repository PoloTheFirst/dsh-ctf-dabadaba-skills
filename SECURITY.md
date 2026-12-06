# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `1.x` | Yes |

## Scope & Authorized-Use Policy

`dsh-ctf-dabadaba-skills` provides analytical workflows and read-only triage scripts for authorized CTF competitions, lab ranges, and defensive security engineering. Pull requests containing offensive exploit payloads, web shells, credential harvesters, C2 tooling, private competition flags, or real user credentials/PII will be rejected.

## Reporting a Vulnerability

If you discover a security defect in the Cordis plugin loader (`src/index.ts`), bundled scripts (`skills/*/scripts/`), or skill safety guardrails:

1. **Do not** open a public issue containing active exploit details or sensitive credentials.
2. Report privately via [GitHub Security Advisories](https://github.com/PoloTheFirst/dsh-ctf-dabadaba-skills/security/advisories/new) on `PoloTheFirst/dsh-ctf-dabadaba-skills`.
3. Include reproduction steps, affected version, and suggested mitigation. Maintainers aim to acknowledge reports within 72 hours.
