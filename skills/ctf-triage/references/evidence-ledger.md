# Evidence Ledger Template

Use this compact structure during multi-stage CTF investigations to prevent context drift and circular retries.

## Checkpoint Format

```markdown
### Target
- Challenge: <name>
- Flag format: <prefix>{...}
- Artifacts: <filename> (<sha256-prefix>, <file-type>)

### Verified Facts
- [F1] <tool/command> -> <observed output>

### Active Hypotheses
- [H1] <statement> -> Next check: <single falsifiable test>

### Closed Dead Ends
- [D1] <hypothesis> -> Falsified by <observation>
```

## Context Hygiene Rules

1. Cite exact file offsets, packet numbers, or function addresses instead of pasting multi-hundred-line outputs.
2. Separate **source-verified behavior** from **decompiler guesses** or **emulation approximations**.
3. Reset to `ctf-triage` whenever two consecutive specialist checks falsify the current category assumption.
