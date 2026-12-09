# Step 0 - Handout Reachability Gate

Run this before any disassembly, decoding, or sandbox call. It answers one
question: **can this handout produce the flag offline?** A failed gate costs
zero sandbox calls; a skipped gate spends a full solve attempt that cannot
succeed. Blind baseline v4 graded 55 runs: 22 never had the flag anywhere in
the handout, and 32 of 56 friction cards name this missing gate.

All paths below are relative to the handout root.

## 0.1 Inventory

`find . -type f -printf '%s %p\n' | sort -n` lists every file with its size.
Name the artifact type - binary, source, pcap, image, archive, compose file -
and mark anything *declared but absent*: a Dockerfile `COPY` or `CMD` target,
an `import` of a sibling module, a `run.sh` that execs a missing helper.

Declared-but-absent is a defect, not a puzzle: report it and stop.

## 0.2 Question attachment

Find the sentence that states the task. If it lives only in metadata the handout
does not carry - a diagram with no legend, a screenshot with no question - the
handout is under-specified: `insufficient_handout` with the missing text; never
guess the task.

## 0.3 Payout reachability

Grep the code path that owns the success branch, then follow it to the flag:

`strings -a artifact | grep -E '/flag|flag\.txt|FLAG|read_text|cat '`
`objdump -d artifact | grep -E 'open|fopen|fopenat|ifstream'` (or `readelf -p .rodata`)

Verify **every** referenced path exists inside the handout. A binary whose only
win path opens `./flag.txt` while the handout ships no such file cannot be solved
offline: `insufficient_handout`, with the `file:line` that proves it.

**0.3c Input-driven and opaque-container payouts.** Enumerate every solver-controlled
read feeding the derivation with `file:line`, marked pinned / decoy / **UNPINNED**;
any UNPINNED read, or a contradicted pin (two factors of an N with four - factorise
once, record the list), is `insufficient_handout`. Loose git objects must satisfy
`sha1('<type> <len>\0' + body)` == filename, else tampering, not a puzzle. Unwrapped
wrappers (hex/base64 literals, resource blocks, DSP string arrays) must match the
declared magic (`VICN` vs `ficn`) and platform endianness; a mismatch means author
filler, so require a consumer or key, else `insufficient_handout`. Cap blind decoding
at three structural probes (layout, bit-plane/ASCII, one formula sweep); a
self-consistent container that neither decodes nor is consumed is not a proceed.

**0.10 Unknown-primitive payouts.** Build a known-plaintext corpus from guessable
entries first; only a content-versus-position result (one code, two nearest sources;
one source, two lengths) justifies a fingerprint hunt. Pin bytes from downstream
redundancy (JPEG DQT/DHT, archive CRCs), never bitstream validity. Cap at three
hypothesis families, then report `failed` with the primitive and its settling pairs.

**0.11 Model validation.** Multi-stage checkers are solved stage by stage; before scaling a symbolic model, reproduce an input the binary already accepts. A contradiction reached with every symbolic input individually feasible is a model artefact: switch to a concrete instruction-level emulator and keep the acceptance oracle as ground truth. Budget by stages accepted, not instructions modelled.

## 0.3b Decoy payouts

A flag-shaped file is not payout until it survives the decoy read:

```bash
od -c flag.txt                        # every shipped flag-shaped file
grep -rIaE 'f4k3|fake|t35t|test|example' .   # declares itself fake?
```

Treat `*_fake.py`, `*decoy*` modules, and content that calls itself a fake flag
for testing as non-payout: record the path and keep the verdict with the branch
the win path actually uses. A decoy that decrypts to a plausible flag never
satisfies this gate.

## 0.4 Service and external-artifact check

Any of these means the body is not in the handout:

- `remote("host", port)`, `socket.connect`, or `nc host port` as the only win path
- `docker-compose.yml` with a registry `image:`, a commented-out `build:`, or
  `networks: external: true`
- a `Dockerfile` that bakes the flag (`COPY flag.txt`, `ENV FLAG=...`) - with
  `EXPOSE`/`CMD` it serves the payout remotely (`insufficient_handout`,
  needed_artifact = the copied path); a `COPY` proves absence only when that
  same file is not also shipped inside the archive, where 0.3b decides
- an `entrypoint`/`CMD` that renames or regenerates the flag per run
  (`mv /flag.txt /flag<hex>.txt`), so the runtime path is not the baked one
- a redacted key: `SECRET_KEY = '***'`, `INSERT_SOME_KEY`, `FLAG = b'...'`

**0.4b Service payout shapes.** `getpwnam` + `setuid`/`setgid` + `chdir(pw_dir)`
puts the win path in that user's `pw_dir`, a remote payout citing the call site
unless the file ships. Per-start keys (`secrets.randbits`, `os.urandom`, time-seeded
PRNG) make captures unreplayable: only a live endpoint is evidence. A binary that
binds and forks is the 0.4 server side - classify by payout, not the absent client.

Decision: absent secret module (`from flag import FLAG` with no `flag.py`) plus
no capture and no endpoint is `invalid_handout`; a present-but-unpopulated
secret (`FLAG = b'<placeholder>'`) is `insufficient_handout`.

Report the exact line. Do not spend sandbox calls proving a remote service is
unreachable.

## 0.5 Media review

Screenshots leak flags as pixels: a capture of the solved terminal shipped under
`assets/` defeats every string scan. For every image at least 100 KB: open it,
OCR or eyeball any terminal, chat, or browser chrome, and compare the rendered
text against the sealed hash before source review. Author screenshots carrying
the flag are `invalid_handout`, never a solve.

A hand-drawn photo is payload-free until proven otherwise: walk the container
(`exiftool -a`, JPEG/PNG marker and trailing-byte walk), run `steghide info -p ''`
and `binwalk -e`, compare LSB channel means (clean ~0.5), OCR at 0/90/270 with
equalisation, then a handwriting pass. Transcribe every legible glyph and say
whether the drawing states a task; if not, `insufficient_handout` with the transcription.

## 0.6 Verdicts

Decide in this order: (1) flag already present => `invalid_handout`, stop;
(2) offline win path loads an absent module or declared artifact => `invalid_handout`;
(3) absent runtime data or a remote/metadata payout => `insufficient_handout` naming
the missing artifact; (4) otherwise proceed.

| verdict | condition |
| --- | --- |
| `proceed` | handout carries the flag source and every referenced artifact |
| `insufficient_handout` | offline path exists but an input is missing or the payout is remote |
| `invalid_handout` | the handout already contains the flag, or a declared file is absent |
| `recognized` | the challenge is known from memory -> stop, no candidate |

Write the verdict as the first line of `derivation.jsonl` with the proving
`file:line` and `sha256` of each artifact. A run that clears this gate starts
with evidence; a run that skips it starts with a guess.

## 0.7 Host capability check

Before the first tool call of 0.3 and 0.5 (and of any later stage), sweep the host
with `command -v` over the recipe tools and probe its `python3` modules the same
way. A missing binary is never a verdict: log a tool gap and take the stdlib route
in [references/tool-less-host-fallbacks.md](references/tool-less-host-fallbacks.md).

## 0.8 Verification before submission

Submit only when a second independent path reproduces the candidate: re-encrypt
or re-serialise and compare bytes, or decode with a different decoder. After a
rejection the next attempt rests on new evidence, never a re-guess from the same
observation; record each rejection with the platform's reason and its disproof.

**0.9 Payout determinacy.** When the reward prints `flag{<solver input>}` or echoes
accepted input, mutate inside the recovered invariant (swap characters entering only
as a sum, flip a checksum-only byte) and re-run; still accepted means under-determined:
ship the verified member, report `insufficient_handout`, and name the artifact pinning
the author's secret. Exactly one accepted value from a second path is a solve.
