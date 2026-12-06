---
name: ctf-ai-ml
description: Evaluates AI, machine learning, and LLM security CTF challenges including model artifact safety (safetensors, ONNX, pickle), tensor/weight inspection, adversarial robustness concepts, and guardrail testing. Use for ML or LLM CTF tasks.
license: MIT
compatibility: python3 >= 3.10 with numpy, safetensors, onnx, onnxruntime; optional garak and scikit-learn.
metadata:
  category: ai-ml
  version: "1.0.0"
  upstream: "ljagiello/ctf-skills (MIT, rewritten)"
---

# CTF AI, ML & LLM Security Analysis

Inspect serialized ML models safely, evaluate decision-boundary robustness mathematically, and test LLM/agent guardrail architectures inside authorized CTF sandboxes.

## Step 1 — Safe Model Artifact Intake

Never call `torch.load(..., weights_only=False)` or `pickle.load()` on untrusted `.pt`, `.pth`, `.pkl`, or `.joblib` challenge files—pickle deserialization executes arbitrary Python callables.

1. Identify artifact format first (`file`, ZIP header inspection, or Python `pickletools.dis` read-only opcode inspection):
   ```bash
   python3 -m pickletools <file.pkl> | head -n 60
   ```
2. Prefer safe inspection formats:
   - `.safetensors`: inspect header JSON metadata and tensor shapes without executing code.
   - `.onnx`: inspect graph nodes, initializers, input/output shapes, and embedded metadata via `onnx.load()`.

## Step 2 — Classify the AI/ML Challenge Mechanism

Load [references/model-formats-and-robustness.md](references/model-formats-and-robustness.md):

1. **Model Weight & Architecture Forensics:** Check hidden layers, custom bias vectors, ASCII-encoded weights, embedded metadata strings, or trigger-sensitive feature weights.
2. **Adversarial & Classifier Robustness:** Analyze model decision boundaries, input preprocessing normalization, gradient sensitivity (`L_inf` / `L_2` perturbation bounds), and feature-importance attribution mathematically.
3. **LLM & Agent Guardrail Evaluation:** Inspect system-boundary separation (trusted instructions vs. untrusted tool/user inputs), output filter logic, tool-argument validation, and indirect context boundaries conceptually; verify mitigations such as structured output schemas and deterministic allowlists.

## Step 3 — Verification & Defensive Takeaways

- Verify numerical outputs deterministically with fixed random seeds and exact tensor tolerances (`np.allclose`).
- Summarize both the root failure mode (e.g., unsafe pickle loader, missing input bounds, unvalidated tool boundary) and the defensive countermeasure (`safetensors`, `weights_only=True`, least-privilege tool gating).

## References

- [references/model-formats-and-robustness.md](references/model-formats-and-robustness.md) — Safe tensor/ONNX/pickle inspection commands and robustness evaluation checklist.
