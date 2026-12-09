# Evidence Ledger Template

Use this compact structure during multi-stage CTF investigations to prevent context drift and circular retries.

## 0. Prior work

Before the first tool call, search the workspace for an earlier attempt at the
same target: same artifact hash, same service host, or same filename. Read that
ledger and start from its recorded dead ends instead of repeating them. When a
prior ledger exists and is sound, continue it rather than forking a second one.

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
