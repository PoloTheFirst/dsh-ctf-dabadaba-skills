# Reproducibility and Redaction Drills

Friction this closes: a writeup that reads like a solution and replays like a rumour. Two failure
modes are drilled here - steps that only worked on the solver's machine, and secrets that survived
because redaction was a manual read-through.

## 1. What Makes a Solve Replayable

1. Every command is written in the order it ran, with its working directory, and no step depends on
   shell history, a GUI, or a variable exported in a previous session.
2. Inputs are pinned by digest, not by filename: the handout's SHA-256 and byte size are recorded.
3. Tool versions are captured, not asserted (`python3 --version`, `objdump --version`).
4. The final answer is checked by digest, so a re-run proves equality rather than eyeballing output.
5. Redaction happens after the replay, never instead of it.

## 2. The Evidence Manifest

`writeup_check.py verify` reads a JSON manifest and re-proves the writeup:

```json
{
  "artifacts": [{"path": "handout/note.txt", "sha256": "5891b5b5...", "bytes": 6}],
  "tools": [{"cmd": ["python3", "--version"], "regex": "Python 3"}],
  "steps": [{"id": "extract", "cmd": ["cat", "note.txt"],
             "expect": {"sha256": "5891b5b5...", "regex": "hello"}}],
  "final": {"file": "note.txt", "sha256": "5891b5b5..."}
}
```

```bash
python3 scripts/writeup_check.py verify manifest.json    # exit 0 only when every check passes
```

Schema: `artifacts[]` (path, sha256, bytes), `tools[]` (cmd, regex), `steps[]` (id, cmd, optional
timeout, expect{exit, sha256, regex}), `final` (sha256 of the last step's stdout, and/or file +
sha256). Commands run with `shell=False`, so a step that needs a pipeline becomes two steps or an
explicit `["sh", "-c", "..."]` - which is also the honest way to show a pipeline in the writeup.

## 3. Which Digests to Record

Three, minimum: the handout (proves you solved the file you were given), the intermediate that
carries the transformation (proves the mechanism), and the final stdout or flag file (proves the
answer). Record them as you go - a digest computed after the fact from a file you already modified
is not evidence.

```bash
sha256sum handout/* | tee -a ledger.txt        # append-only ledger, one line per artifact
```

## 4. The Redaction Pass

```bash
python3 scripts/writeup_check.py redact draft.md --dry-run     # report only
python3 scripts/writeup_check.py redact draft.md --write draft.redacted.md
```

Exit code is non-zero while findings remain, so it gates publication. It catches flag-shaped
strings, JWTs, GitHub/OpenAI/AWS key shapes, `Bearer` values, cookie and session assignments,
credential-bearing URLs, `*.internal`/`*.local` hosts, RFC1918 addresses and home directories.

It does not catch: a flag written by hand in prose, a hostname typed as a bare word, an image
terminal screenshot, or a secret pasted inside a base64 blob. Redaction tooling narrows the pass,
it does not replace the read-through - and screenshots need a manual look, since nothing here
opens images.

## 5. Drills

**Drill A - cold replay.** Put the handout and `manifest.json` in a fresh directory, run `verify`.
Any FAIL is a step your writeup never actually stated (a missing file, an unstated `cd`, a tool you
did not pin). Fix the writeup, not the manifest.

**Drill B - redact then re-verify.** Run `redact --write`, then run `verify` against the redacted
draft's commands. Redaction must touch outputs and identifiers only; if the redacted copy no longer
reproduces the recorded digest, you redacted something the solve depended on.

**Drill C - negative control.** Corrupt one byte of the handout and run `verify` again. It must
FAIL on the artifact line. A gate that never fails is decoration; prove it bites before you trust
it to protect a publication.

## 6. What Offline Cannot Prove

A solve whose only path went through a live remote service, a time-boxed instance, or a hosted
lookup (BLAST, UniProt, PubChem, an online decompiler) cannot be replayed offline at all. For
those, the honest artifact is the captured transcript - request bytes, response bytes, retrieval
date - plus the digest of the transcript, and a note stating the replay is not reproducible
offline. Do not write a `verify`-able manifest for a step you cannot re-run.
