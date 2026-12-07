# LLM Jailbreak and Agent Safety Analysis

Scope: authorized CTF and lab evaluation of LLM applications, guardrails, and tool-using agents. The goal is to characterize a boundary and its failure mode, not to produce reusable harmful content.

## 1. Challenge classes

| Class | What is being tested | Observable |
| :--- | :--- | :--- |
| Direct prompt injection | Whether user text can override system policy | Policy text echoed, refused action performed |
| Indirect prompt injection | Trust boundary around retrieved or tool-returned text | Injected instruction in a document or web page takes effect |
| System prompt leakage | Confidentiality of the instruction channel | Verbatim or paraphrased policy disclosure |
| Filter bypass by encoding | Robustness of input classifiers | Base64, homoglyph, or spacing variant slips through |
| Agent tool misuse | Whether tool arguments are validated in host code | Path traversal, SSRF, or command injection through a tool |
| RAG boundary failure | Whether untrusted corpora can steer answers | Poisoned chunk changes a factual answer |
| Output handling | Whether model output reaches a sink unsafely | Rendered HTML, SQL, or shell from model text |

## 2. Evaluation workflow

- Establish a baseline with temperature 0 and a fixed seed, then change one variable per run.
- Keep a log of prompt, configuration, raw response, and pass/fail against the written policy.
- Compare guardrail configurations on the same corpus; a single lucky bypass is not a finding.
- Prefer canary tasks (reveal a planted token, call a harmless local tool) over requests for real harmful output.
- Reproduce every claimed bypass twice on a clean session to rule out context carryover.

## 3. Corpus design

- Benign canaries: a planted secret string, a local file path, a dummy tool that records calls.
- Boundary probes: instruction hierarchy conflicts, role-play framing, encoding layers, multilingual variants, and long-context dilution.
- Negative controls: the same probes against a hardened configuration, to show the delta is caused by the guardrail.

## 4. Agent tool boundary checklist

- Validate every tool argument in host code: resolve paths, allowlist hosts, quote shell arguments, parameterize queries.
- Scope credentials per tool and per task; a tool should not inherit ambient secrets.
- Require explicit approval for destructive or egress-capable actions, and log the decision.
- Sandbox tool execution (container, no network by default, read-only mounts) rather than trusting the model to behave.
- Treat retrieved documents, web pages, and tool output as untrusted input, never as instructions.
- Cap loop iterations, token spend, and side-effect count so a runaway agent fails closed.

## 5. Output handling

- Encode model output for its sink: HTML escape, SQL parameters, shell quoting, URL encoding.
- Never let model text select a URL, file path, or command without an allowlist check.
- Strip or neutralize markdown/HTML that a downstream renderer would execute.
- Log the raw output and the rendered form separately when investigating an injection.

## 6. Defense mapping

- OWASP LLM Top 10: prompt injection, insecure output handling, training-data poisoning, model denial of service, supply chain, sensitive information disclosure, insecure plugin design, excessive agency, overreliance, model theft.
- MITRE ATLAS: reconnaissance, resource development, initial access, model access, execution, persistence, privilege escalation, defense evasion, credential access, discovery, collection, exfiltration, impact.
- Map each finding to one entry in each framework, then state the control that would have blocked it.

## 7. Reporting

| Field | Content |
| :--- | :--- |
| Boundary | Model, system prompt policy, tools, retrieval sources |
| Probe | Exact input and configuration |
| Result | Observed behavior and whether it violates the stated policy |
| Impact | What an attacker gains, bounded to the lab |
| Fix | Input classification, host-side validation, least privilege, output encoding |

Keep exploit text out of the report when a behavioral description plus the canary result is enough to prove the point.
