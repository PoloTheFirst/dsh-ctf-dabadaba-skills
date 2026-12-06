# LLM Guardrails, Tokenizers & Agent Boundary Evaluation

## Tokenizer & Preprocessing Analysis (`tiktoken`, `transformers`)

- Check exact BPE/WordPiece/SentencePiece token splits using `tiktoken` (local) or **Tiktokenizer (`tiktokenizer.vercel.app`)**—special tokens, Unicode normalization (`NFKC`), invisible characters, and byte-fallback boundaries frequently explain unexpected filter differentials.
- Inspect exact context-window truncation limits, stop sequences, and structured JSON schema parsers enforced by the challenge harness.

## Authorized Red-Team & Evaluation Harnesses

- **`garak`:** Automated LLM vulnerability scanner for measuring policy compliance and filter gaps in authorized CTF/lab endpoints (`garak --model_type rest ...`).
- **`promptfoo` / `PyRIT`:** Deterministic assertion suites for comparing prompt/response behavior across guardrail configurations.
- **`LLM Guard`:** Reference input/output sanitizer architecture illustrating prompt-boundary scanners, PII redaction, and toxicity/topic classifiers.

## Architectural Defense Checklist

1. Separate system control instructions strictly from untrusted user, web, or tool data channels.
2. Validate every downstream tool invocation (paths, SQL queries, URLs) deterministically in host code rather than relying solely on natural-language model instructions.
3. Enforce output schema validation and least-privilege secret scoping so secrets never enter untrusted prompt contexts.

## Extended LLM Guardrails, RAG Pipelines & Taxonomies (Atlas §16.3–16.4)

- **Guardrail & red-team harnesses:** `Counterfit`, `Rebuff`, and `NeMo Guardrails` alongside `garak`, `pyrit`, `promptfoo`, and `llm-guard`.
- **Agent & RAG boundary auditing:** Inspect `LangChain` / `LlamaIndex` / `Semantic Kernel` retriever queries, document chunking, tool schemas, and execution sandboxes (`Docker`, `gVisor`, `Firecracker`).
- **Standard taxonomies:** Map findings against **OWASP LLM Top 10** and **MITRE ATLAS** (prompt injection, sensitive information disclosure, excessive agency, supply-chain/serialization risks, data/RAG poisoning).
